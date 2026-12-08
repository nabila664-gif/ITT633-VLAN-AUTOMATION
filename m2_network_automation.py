

import socket
import time
import re
from datetime import datetime

HOST = "192.168.56.101"

SWITCHES = {
    "OVS1-CORE": {
        "port": 5002,
        "trunks": {
            "eth0": {10, 20, 30, 50, 99},
            "eth1": {10, 20, 30, 50, 99},
        },
        "access": {
            "eth2": 99,
        },
    },
    "OVS2-ACCESS": {
        "port": 5000,
        "trunks": {
            "eth0": {10, 20, 30, 50, 99},
        },
        "access": {
            "eth1": 10,
            "eth2": 20,
            "eth3": 30,
        },
    },
    "OVS3-ACCESS": {
        "port": 5004,
        "trunks": {
            "eth0": {10, 20, 30, 50, 99},
        },
        "access": {
            "eth1": 10,
            "eth2": 20,
            "eth3": 50,
        },
    },
}


def get_ovs_config(console_port):
    with socket.create_connection(
        (HOST, console_port), timeout=5
    ) as sock:

        sock.settimeout(1)
        time.sleep(0.3)

        # Clear initial console output
        try:
            while True:
                sock.recv(4096)
        except socket.timeout:
            pass

        # Read-only command
        sock.sendall(b"ovs-vsctl show\r\n")
        time.sleep(0.5)

        output = bytearray()

        try:
            while True:
                data = sock.recv(4096)
                if not data:
                    break
                output.extend(data)
        except socket.timeout:
            pass

        return output.decode("utf-8", errors="replace")


def parse_ports(config):
    ports = {}
    current_port = None

    for line in config.splitlines():
        port_match = re.match(
            r"\s*Port (eth\d+)\s*$", line
        )

        if port_match:
            current_port = port_match.group(1)
            ports[current_port] = {
                "trunks": None,
                "tag": None,
            }
            continue

        if current_port is None:
            continue

        trunk_match = re.search(
            r"trunks:\s*\[([^\]]*)\]", line
        )
        tag_match = re.search(r"\btag:\s*(\d+)", line)

        if trunk_match:
            vlan_text = trunk_match.group(1)
            ports[current_port]["trunks"] = {
                int(value.strip())
                for value in vlan_text.split(",")
                if value.strip().isdigit()
            }

        if tag_match:
            ports[current_port]["tag"] = int(
                tag_match.group(1)
            )

    return ports


def verify_switch(name, settings):
    print(f"\n===== {name} =====")

    config = get_ovs_config(settings["port"])
    actual_ports = parse_ports(config)

    results = []

    for port, expected_vlans in settings["trunks"].items():
        actual = actual_ports.get(port, {}).get("trunks")

        passed = actual == expected_vlans

        if actual is None:
            actual_text = "No trunk configuration"
        else:
            actual_text = str(sorted(actual))

        status = "PASS" if passed else "FAIL"

        message = (
            f"{status}: {name} {port} trunk | "
            f"Expected: {sorted(expected_vlans)} | "
            f"Actual: {actual_text}"
        )

        print(message)
        results.append((passed, message))

    for port, expected_vlan in settings["access"].items():
        actual = actual_ports.get(port, {}).get("tag")

        passed = actual == expected_vlan

        status = "PASS" if passed else "FAIL"
        actual_text = str(actual) if actual is not None else "Not configured"

        message = (
            f"{status}: {name} {port} access | "
            f"Expected VLAN: {expected_vlan} | "
            f"Actual VLAN: {actual_text}"
        )

        print(message)
        results.append((passed, message))

    return results


def main():
    report = [
        "M2 NETWORK AUTOMATION VERIFICATION REPORT",
        f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"GNS3 VM: {HOST}",
        "=" * 55,
    ]

    total_pass = 0
    total_fail = 0

    for name, settings in SWITCHES.items():
        try:
            results = verify_switch(name, settings)

            for passed, message in results:
                report.append(message)

                if passed:
                    total_pass += 1
                else:
                    total_fail += 1

        except OSError as error:
            message = (
                f"ERROR: {name} connection failed: {error}"
            )
            print(message)
            report.append(message)
            total_fail += 1

    report.extend([
        "=" * 55,
        f"Checks passed: {total_pass}",
        f"Checks failed: {total_fail}",
        f"Total checks: {total_pass + total_fail}",
    ])

    with open(
        "m2_verification_report.txt",
        "w",
        encoding="utf-8",
    ) as file:
        file.write("\n".join(report) + "\n")

    print("\nReport saved: m2_verification_report.txt")
    print(f"Passed: {total_pass} | Failed: {total_fail}")


if __name__ == "__main__":
    main()
