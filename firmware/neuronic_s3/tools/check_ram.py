"""Stops the build if code that must run without the flash is not in RAM, or if a function of the
firmware was silently replaced by one of the chip's ROM.

    python tools/check_ram.py --nm <xtensa nm> <elf> [<library> ...]

The linker scripts of ESP-IDF give fixed addresses to thousands of ROM functions, and such a name
wins against our own function without a word. It happened with usb_read and usb_write.

While the chip writes to its flash, only code and tables in RAM can run. The interrupts, the pins,
SPI, the sampling path and every way that switches off in an emergency must be there. The firmware
also never writes to the flash while a board is on (store.c), so this is the second safeguard."""
import argparse
import re
import subprocess
import sys

ROM = (0x40000000, 0x40060000)
FLASH = (0x42000000, 0x44000000)
IRAM = (0x40374000, 0x403E0000)
DRAM = (0x3FC88000, 0x3FCF0000)

EVERYWHERE = """
    __wrap_panicHandler __wrap_xt_unhandled_exception __wrap_esp_restart esp_task_wdt_isr_user_handler
    emergency_off xt_highint5
    neu_core_step neu_core_line neu_stream_put_sample neu_stream_put_note neu_stream_read
    neu_lines_pop
    vTaskDelay
"""
CHIP = """
    neu_hal_now neu_hal_breathe now_ticks delay_us spin_us pin_write pin_read spi_transfer transfer
    capture_isr capture_arm capture_disarm capture_pop capture_wait capture_lost fault_latched
    fault_clear neu_edges_put neu_edges_pop
    systimer_hal_get_counter_value vTaskNotifyGiveFromISR vTaskGenericNotifyGiveFromISR
    ulTaskGenericNotifyTake xTaskGetTickCount
"""
# From these no call or jump may lead to the flash, also not through other functions.
ROOTS = """capture_isr xt_highint5 neu_hal_now pin_write pin_read spi_transfer capture_arm
    capture_disarm capture_pop fault_latched fault_clear"""
TABLES = "neu_fast_off s_samples s_core sampler_stream"
TABLES_CHIP = "gpio_of s_edges"
# The compiler may build these into their callers. Then the caller is checked instead.
MAY_BE_MISSING = set("""now_ticks spin_us transfer capture_lost neu_edges_put neu_edges_pop pin_read
    vTaskNotifyGiveFromISR neu_core_line gpio_of""".split())


def calls(objdump, elf):
    """Function name -> names and addresses of everything it refers to by name."""
    text = subprocess.run([objdump, "-d", "-j", ".iram0.text", elf], capture_output=True, text=True, check=True).stdout
    refers, name = {}, ""
    for line in text.splitlines():
        m = re.match(r"[0-9a-f]{8} <(.+)>:$", line)
        if m:
            name = m[1]
            refers[name] = set()
        else:  # call8 40384cdc <f>   or   l32r a8, 40374710 <x> (4200a57c <f>)
            for address, other in re.findall(r"([0-9a-f]{8}) <([^>+]+)>", line):
                refers[name].add((other, int(address, 16)))
    return refers


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--nm", required=True)
    a.add_argument("elf")
    a.add_argument("libraries", nargs="*")
    a = a.parse_args()
    symbols = {}
    for line in subprocess.run([a.nm, a.elf], capture_output=True, text=True, check=True).stdout.splitlines():
        m = re.match(r"([0-9a-f]{8}) \w (\S+)$", line)
        if m:  # a function that was split or copied has a name like transfer$part$0
            symbols.setdefault(re.split(r"[.$]", m[2])[0], []).append(int(m[1], 16))
    chip = "wifi_radio_off" in symbols and "sim_board_init" not in symbols
    bad = []

    def look(names, area, kind):
        for name in names.split():
            if name not in symbols:
                if name not in MAY_BE_MISSING:
                    bad.append(f"{name} is not in the program")
            for address in symbols.get(name, []):
                if not area[0] <= address < area[1]:
                    bad.append(f"{name} at 0x{address:08x} is not in {kind}")

    look(EVERYWHERE + (CHIP if chip else ""), IRAM, "RAM for code")
    look(TABLES + (" " + TABLES_CHIP if chip else ""), DRAM, "RAM for data")
    for library in a.libraries:
        for line in subprocess.run([a.nm, library], capture_output=True, text=True, check=True).stdout.splitlines():
            m = re.match(r"[0-9a-f]{8} [TDBRW] (\S+)$", line)
            if m and any(ROM[0] <= address < ROM[1] for address in symbols.get(m[1], [])):
                bad.append(f"{m[1]} is ours, but the program uses a ROM function of the same name")

    refers = calls(a.nm.replace("nm.exe", "objdump.exe") if a.nm.endswith(".exe") else a.nm[:-2] + "objdump", a.elf)
    todo = [(r, r) for r in ROOTS.split() if r in refers]
    if chip and len(todo) < len(ROOTS.split()) - 1:
        bad.append("the start functions of the call check are missing")
    seen = set()
    while todo:
        name, way = todo.pop()
        if name in seen:
            continue
        seen.add(name)
        for other, address in refers.get(name, ()):
            if FLASH[0] <= address < FLASH[1]:
                bad.append(f"{way} > {other}: code in the flash")
            else:
                todo.append((other, f"{way} > {other}"))
    if bad:
        print("check_ram: FAILED\n  " + "\n  ".join(bad))
        return 1
    print(f"check_ram: OK, {len((EVERYWHERE + (CHIP if chip else '')).split())} functions are in RAM, {len(seen)} functions looked through for calls to the flash")
    return 0


if __name__ == "__main__":
    sys.exit(main())
