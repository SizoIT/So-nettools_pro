from flask import Flask, render_template, request
import ipaddress, os, platform
import subprocess

app = Flask(__name__)

# history to display in dashboard
subnet_history = []
scan_history = []

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/subnetting", methods=["GET", "POST"])
def subnetting():
    results = []
    if request.method == "POST":
        network_input = request.form.get("network")
        num_subnets = int(request.form.get("num_subnets"))
        try:
            network = ipaddress.ip_network(network_input, strict=False)
            new_prefix = network.prefixlen
            while (2 ** (new_prefix - network.prefixlen)) < num_subnets:
                new_prefix += 1
            subnets = list(network.subnets(new_prefix=new_prefix))
            for subnet in subnets[:num_subnets]:
                results.append({
                    'Subnet': str(subnet),
                    'Mask': str(subnet.netmask),
                    'Broadcast': str(subnet.broadcast_address),
                    'Usable Hosts': subnet.num_addresses - 2
                })
            subnet_history.append({'network': network_input, 'num_subnets': num_subnets})
        except Exception as e:
            results.append({'error': str(e)})
    return render_template("subnetting.html", results=results)

@app.route("/scanner", methods=["GET", "POST"])
def scanner():
    live_hosts = []
    if request.method == "POST":
        ip_base = request.form.get("ip_base")
        try:
            for i in range(1, 10):  # scan .1 to .9 for speed
                ip = f"{ip_base}.{i}"
                param = "-n" if platform.system().lower()=="windows" else "-c"
                cmd = ["ping", param, "1", ip]
                r = subprocess.run(cmd, stdout=subprocess.DEVNULL)
                if r.returncode == 0:
                    live_hosts.append(ip)
            scan_history.append({'ip_base': ip_base, 'found': len(live_hosts)})
        except Exception as e:
            live_hosts.append(f"Error: {e}")
    return render_template("scanner.html", live_hosts=live_hosts)

@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html", subnet_history=subnet_history, scan_history=scan_history)

@app.route("/about")
def about():
    return render_template("about.html")

@app.route("/settings")
def settings():
    return render_template("settings.html")

if __name__ == "__main__":
    app.run(debug=True)
