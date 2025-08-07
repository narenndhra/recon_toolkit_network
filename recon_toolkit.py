#!/usr/bin/env python3
"""
Recon Toolkit Combined Script
-----------------------------

This script automates reconnaissance tasks on a list of target IPs provided in a file named 'ip.txt'.

🛠️ Supported Tools:
1. Nmap      - Run any custom Nmap command (e.g., with NSE scripts, MTU scan, etc.)
2. SSLScan   - Run sslscan and generate certificate/SSL output screenshots
3. Dirsearch - Perform directory brute-forcing on HTTPS services and capture filtered results

📂 Expected Input:
- A file named `ip.txt` must be present in the same folder.
- It should contain one IP address or domain per line.

🖼️ Output:
- HTML + PNG screenshot per IP saved into:
    - `nmap_results/`
    - `sslscan_results/`
    - `dirsearch_results/`

▶️ Usage:
$ python3 recon_toolkit_combined.py --tool nmap --command "nmap -Pn -sV --script=http-title"
$ python3 recon_toolkit_combined.py --tool sslscan
$ python3 recon_toolkit_combined.py --tool dirsearch

✅ Built for security teams to speed up recon reporting.
"""

import argparse
import subprocess
import os
import re
import json
import psutil
import gc
import time
import textwrap
from PIL import Image, ImageDraw, ImageFont
from tqdm import tqdm
from concurrent.futures import ThreadPoolExecutor, as_completed

def read_ips():
    if not os.path.exists("ip.txt"):
        print("❌ ip.txt not found.")
        exit(1)
    with open("ip.txt", "r") as file:
        return [line.strip() for line in file if line.strip()]

def ensure_folder(folder):
    os.makedirs(folder, exist_ok=True)

def generate_screenshot(html_file):
    image_file = html_file.replace(".html", ".png")
    subprocess.run(["wkhtmltoimage", html_file, image_file], check=True)
    return image_file

# ---------------------------
# NMAP MODE
# ---------------------------
def run_nmap(ip, command):
    full_command = f"{command} {ip}"
    result = subprocess.run(full_command, shell=True, capture_output=True, text=True)
    return full_command, result.stdout

def nmap_html(ip, command, output, folder):
    fname = os.path.join(folder, f"{ip.replace('.', '_')}.html")
    content = f"""<html><body style='background:black; color:white; font-family:monospace'>
    <pre><span style='color:red'><strong>Command:</strong> {command}</span><br><br>{output}</pre></body></html>"""
    with open(fname, "w") as f:
        f.write(content)
    return fname

def run_nmap_batch(cmd):
    folder = "nmap_results"
    ensure_folder(folder)
    ips = read_ips()
    progress = {}

    with tqdm(total=len(ips), desc="Nmap Scan") as bar:
        with ThreadPoolExecutor(max_workers=5) as pool:
            futures = {pool.submit(process_nmap_ip, ip, cmd, folder, progress): ip for ip in ips}
            for f in as_completed(futures):
                bar.update(1)
    report(progress)

def process_nmap_ip(ip, cmd, folder, progress):
    try:
        full_cmd, out = run_nmap(ip, cmd)
        html = nmap_html(ip, full_cmd, out, folder)
        generate_screenshot(html)
        os.remove(html)
        progress[ip] = "Success"
    except Exception as e:
        progress[ip] = f"Error: {e}"

# ---------------------------
# SSLSCAN MODE
# ---------------------------
def strip_ansi(text):
    return re.sub(r'\x1b\\[[0-9;]*m', '', text)

def run_sslscan(ip):
    result = subprocess.run(f"sslscan {ip}", shell=True, capture_output=True, text=True)
    return f"sslscan {ip}", strip_ansi(result.stdout)

def draw_ssl_image(ip, command, output, folder):
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 16)
    lines = output.splitlines()
    lines.insert(0, f"Command: {command}")
    chunks = [lines[i:i+50] for i in range(0, len(lines), 50)]

    for i, chunk in enumerate(chunks):
        img = Image.new("RGB", (1024, len(chunk)*22+20), color="#0C0C0C")
        draw = ImageDraw.Draw(img)
        y = 10
        for line in chunk:
            draw.text((10, y), line, font=font, fill="#C0C0C0")
            y += 22
        img.save(os.path.join(folder, f"{ip.replace('.', '_')}_part{i+1}.png"))

def run_sslscan_batch():
    folder = "sslscan_results"
    ensure_folder(folder)
    ips = read_ips()
    progress = {}

    with tqdm(total=len(ips), desc="SSLScan") as bar:
        with ThreadPoolExecutor(max_workers=5) as pool:
            futures = {pool.submit(process_ssl_ip, ip, folder, progress): ip for ip in ips}
            for f in as_completed(futures):
                bar.update(1)
    report(progress)

def process_ssl_ip(ip, folder, progress):
    try:
        cmd, out = run_sslscan(ip)
        draw_ssl_image(ip, cmd, out, folder)
        progress[ip] = "Success"
    except Exception as e:
        progress[ip] = f"Error: {e}"

# ---------------------------
# DIRSEARCH MODE
# ---------------------------
MEM_LIMIT = 0.75 * psutil.virtual_memory().total

def run_dirsearch(ip):
    out_file = f"{ip.replace('.', '_')}.json"
    cmd = f"dirsearch -u https://{ip}/ -x 204,400,401,403,404,500,502 -t 50 --format json -o {out_file}"
    subprocess.run(cmd, shell=True, check=True)
    return cmd, out_file

def filter_dirsearch(json_data):
    groups = {}
    for r in json_data['results']:
        if r['status'] == 200:
            k = (r['status'], r['content-length'])
            groups.setdefault(k, []).append(r)
    return [r for group in groups.values() for r in group[:5]]

def format_dirsearch(cmd, json_data, results):
    lines = [f"Command: {cmd}"]
    for r in results:
        lines.append(f"{r['status']} - {r['content-length']}B - {r['url']}")
    return "<br>".join(lines)

def save_dirsearch_html(ip, formatted, cmd, folder):
    path = os.path.join(folder, f"{ip.replace('.', '_')}.html")
    html = f"<html><body style='background:black; color:white; font-family:monospace'><pre>{formatted}</pre></body></html>"
    with open(path, "w") as f:
        f.write(html)
    return path

def run_dirsearch_batch():
    folder = "dirsearch_results"
    ensure_folder(folder)
    ips = read_ips()
    progress = {}

    with tqdm(total=len(ips), desc="Dirsearch") as bar:
        with ThreadPoolExecutor(max_workers=3) as pool:
            futures = {}
            for ip in ips:
                while psutil.virtual_memory().used > MEM_LIMIT:
                    time.sleep(1)
                futures[pool.submit(process_dir_ip, ip, folder, progress)] = ip
            for f in as_completed(futures):
                bar.update(1)
    report(progress)

def process_dir_ip(ip, folder, progress):
    try:
        cmd, out_file = run_dirsearch(ip)
        with open(out_file) as jf:
            data = json.load(jf)
        filtered = filter_dirsearch(data)
        if not filtered:
            progress[ip] = "No valid 200 responses"
            return
        formatted = format_dirsearch(cmd, data, filtered)
        html = save_dirsearch_html(ip, formatted, cmd, folder)
        generate_screenshot(html)
        os.remove(html)
        os.remove(out_file)
        gc.collect()
        progress[ip] = "Success"
    except Exception as e:
        progress[ip] = f"Error: {e}"

# ---------------------------
# Report & Entry
# ---------------------------
def report(progress_data):
    print("\\nSummary Report:")
    for ip, result in progress_data.items():
        print(f"{ip}: {result}")

def main():
    parser = argparse.ArgumentParser(description="Recon Toolkit Combined Script")
    parser.add_argument("--tool", choices=["nmap", "sslscan", "dirsearch"], required=True, help="Tool to run")
    parser.add_argument("--command", help="Nmap command to use (only for --tool nmap)")
    args = parser.parse_args()

    if args.tool == "nmap":
        if not args.command:
            print("❌ Error: --command is required when --tool nmap is selected.")
            exit(1)
        run_nmap_batch(args.command)
    elif args.tool == "sslscan":
        run_sslscan_batch()
    elif args.tool == "dirsearch":
        run_dirsearch_batch()

if __name__ == "__main__":
    main()
