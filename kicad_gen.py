def generate_netlist(data):
    netlist = ""

    netlist += "(export (version D)\n"

    # Components
    for comp in data["components"]:
        netlist += f'  (comp (ref {comp["ref"]}) (value {comp["value"]}))\n'

    # Connections
    for i, conn in enumerate(data["connections"]):
        netlist += f'  (net (code {i}) (node (ref {conn[0]}) (pin 1)) (node (ref {conn[1]}) (pin 1)))\n'

    netlist += ")"

    with open("output.net", "w") as f:
        f.write(netlist)

    print("\n📁 Netlist saved as output.net")