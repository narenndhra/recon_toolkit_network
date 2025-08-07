# 🔍 Recon Toolkit Combined Script

A powerful, unified, and automation-ready Python toolkit to perform reconnaissance and scanning tasks across multiple IP addresses or domains. Designed specifically for penetration testers, red teams, and infosec professionals who want fast, clean, and visual outputs — ready for reporting.

---

## 🚀 Why Use This Toolkit?

- 🖼️ **Screenshot-based Evidence**: Every scan generates HTML and full-page PNG screenshots — ideal for reports.
- 🧠 **Smart Automation**: Multi-threaded scanning with resource checks.
- 📦 **All-in-One**: Run Nmap, SSLScan, and Dirsearch from one place.
- 📁 **Organized Output**: Sorted per tool, per IP, with clean naming.

---

## 📁 Input Format

Create a simple `ip.txt` file with each IP/domain on a new line:

```
192.168.1.1
example.com
10.0.0.5
```

---

## ⚙️ Installation

1. **Install Python requirements**:

```bash
pip install -r requirements.txt
```

2. **Install system dependencies**:

```bash
sudo apt install nmap sslscan wkhtmltopdf
```

Make sure `dirsearch` is installed and accessible in your terminal:
```bash
git clone https://github.com/maurosoria/dirsearch.git
cd dirsearch
sudo ln -s $(pwd)/dirsearch.py /usr/local/bin/dirsearch
```

---

## ▶️ How to Run

```bash
python3 recon_toolkit_combined.py --tool nmap --command "nmap -Pn -sV --script=http-title"
python3 recon_toolkit_combined.py --tool sslscan
python3 recon_toolkit_combined.py --tool dirsearch
```

- `--tool`: Choose which module to run (`nmap`, `sslscan`, or `dirsearch`)
- `--command`: Required **only** for `nmap`. Provide your custom command excluding the IP.

---

## 🛠️ Tool Capabilities

### 1. 🛰️ Nmap

- Accepts **any custom Nmap command** (e.g., `-sV`, `--script`, `-p`, etc.)
- Runs against each target in `ip.txt`
- Outputs:
  - Full Nmap results saved as `.html`
  - Auto-generated `.png` screenshot using `wkhtmltoimage`
  - Saved in `nmap_results/`

---

### 2. 🔐 SSLScan

- Uses `sslscan` to extract and visualize SSL/TLS details
- Highlights:
  - Validity Dates
  - Signature Algorithms
  - Supported Protocols
- Outputs:
  - Multiple image slices if needed per IP
  - Saved in `sslscan_results/`

---

### 3. 🌐 Dirsearch

- Runs `dirsearch` with filtered output (200 OKs only)
- Limits similar content-length responses to reduce noise
- Outputs:
  - Clean HTML with URLs found
  - PNG screenshot
  - Saved in `dirsearch_results/`

---

## 📂 Output Structure

```
nmap_results/
  ├── 192_168_1_1.png
  └── 10_0_0_5.png

sslscan_results/
  ├── example_com_part1.png
  └── example_com_part2.png

dirsearch_results/
  └── 192_168_1_1.png
```

---

## 🧠 Built For

- Red Teamers doing quick passive/active recon
- Report writers needing visual proof of findings
- Students learning recon workflows
- SOC teams conducting proactive investigations

---

## ✍️ Author

**Charan Mukkamala**  
Security Consultant | Entersoft Information Systems  
Recon | Automation | Reporting

> “Don’t just scan. Scan smart, save clean, and report faster.” 🚀
