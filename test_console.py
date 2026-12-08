
import socket
import time
import re

HOST = "192.168.56.101"

SWITCHES = {
    "OVS1-CORE": 5002,
    "OVS2-ACCESS": 5000,
    "OVS3-ACCESS": 5004,
}


def get_ovs_config(port):
    with socket.create_connection((HOST, port), timeout=5) as sock:
        sock.settimeout(1)

        time.sleep(0.5)

        try:
            sock.recv(4096)
        except socket.timeout:
            pass

        sock.sendall(b"ovs-vsctl show\r\n")
        time.sleep(0.5)

        output = bytearray()

        try:
            while True:
                chunk = sock.recv(4096)
                if not chunk:
                    break
                output.extend(chunk)
        except socket.timeout:
            pass

        return output.decode("utf-8", errors="replace")


def display_vlan_config(switch, config):
    current_port = None
    vlan_ports = []

    for line in config.splitlines():
        port_match = re.search(r"Port (eth\d+)", line)

        if port_match:
            current_port = port_match.group(1)
            continue

        if current_port:
            trunk_match = re.search(
                r"trunks:\s*\[([^\]]*)\]", line
            )
            tag_match = re.search(r"tag:\s*(\d+)", line)

            if trunk_match:
                vlans = trunk_match.group(1)
                vlan_ports.append(
                    f"{current_port}: TRUNK VLANs [{vlans}]"
                )
                current_port = None

            elif tag_match:
                vlan_ports.append(
                    f"{current_port}: ACCESS VLAN {tag_match.group(1)}"
                )
                current_port = None

    print(f"\n===== {switch} =====")

    if vlan_ports:
        for item in vlan_ports:
            print(item)
    else:
        print("No trunk/access VLAN settings detected.")

    return vlan_ports


for switch, port in SWITCHES.items():
    try:
        config = get_ovs_config(port)
        display_vlan_config(switch, config)

    except OSError as error:
        print(f"\n===== {switch} =====")
        print(f"Connection failed: {error}")

