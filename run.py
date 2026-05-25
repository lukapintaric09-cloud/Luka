#!/usr/bin/env python3
import socket
import sys
import threading
import time
import webbrowser

from server import main as server_main


def open_browser(url: str) -> None:
    time.sleep(1.0)
    webbrowser.open(url)


def is_port_free(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(0.2)
        return sock.connect_ex(("127.0.0.1", port)) != 0


def pick_port(preferred: int) -> int:
    if is_port_free(preferred):
        return preferred
    for port in range(preferred + 1, preferred + 51):
        if is_port_free(port):
            return port
    raise RuntimeError("Nisam našao slobodan port između 8080 i 8130.")


def main() -> None:
    preferred = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    port = pick_port(preferred)
    url = f"http://127.0.0.1:{port}/web/"

    if port != preferred:
        print(f"Port {preferred} je zauzet. Pokrećem na {port}.")

    print("Mini ERP je spreman. Otvori link:")
    print(url)

    t = threading.Thread(target=open_browser, args=(url,), daemon=True)
    t.start()

    sys.argv = [sys.argv[0], str(port)]
    server_main()


if __name__ == "__main__":
    main()
