from .app import main

if __name__ == "__main__":  # the live view starts a second process that imports this file
    raise SystemExit(main())
