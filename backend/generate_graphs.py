#!/usr/bin/env python3
"""
IAM Gateway Benchmark — Graph Generator
========================================
Generates publication-ready visualizations from benchmark_results.json
for use in the research paper.

Requires: matplotlib, seaborn
Run: pip install matplotlib seaborn
"""

import json
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import os

# Set publication style
plt.style.use('seaborn-v0_8-whitegrid')
sns.set_context("paper", font_scale=1.5)
sns.set_palette("muted")

def load_data(filepath="benchmark_results.json"):
    try:
        with open(filepath, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: {filepath} not found. Run benchmark.py first.")
        return None

def plot_latency(data, output_dir="."):
    if "latency" not in data:
        return
    
    l = data["latency"]
    
    # We will plot the median (p50), p95, and p99 as a bar chart
    metrics = ["p50 (Median)", "p95", "p99", "Mean"]
    values = [l["p50_ms"], l["p95_ms"], l["p99_ms"], l["mean_ms"]]
    
    fig, ax = plt.subplots(figsize=(8, 5))
    bars = sns.barplot(x=metrics, y=values, ax=ax, palette="Blues_d")
    
    # Annotate bars with exact values
    for bar in bars.patches:
        ax.annotate(f'{bar.get_height():.1f} ms', 
                    (bar.get_x() + bar.get_width() / 2., bar.get_height()), 
                    ha='center', va='center', 
                    xytext=(0, 9), 
                    textcoords='offset points',
                    fontsize=12, fontweight='bold')

    ax.set_ylabel("Latency (ms)", fontweight='bold')
    ax.set_title("Gateway Proxy Latency Distribution (Jira)", pad=20, fontweight='bold')
    ax.set_ylim(0, max(values) * 1.2)  # Give some headroom for text
    
    # Add a horizontal line and text to show estimated Atlassian API baseline
    baseline = 300 
    ax.axhline(y=baseline, color='red', linestyle='--', alpha=0.7)
    ax.text(0, baseline + 15, "Estimated Direct API Baseline (~300ms)", color='red', ha='left')
    
    plt.tight_layout()
    output_path = os.path.join(output_dir, "fig_latency.png")
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"✅ Generated {output_path}")
    plt.close()

def plot_security_access(data, output_dir="."):
    if "access_control" not in data:
        return
    
    ac = data["access_control"]
    
    # Exclude the _overall summary key
    categories = [k for k in ac.keys() if k != "_overall"]
    
    # Shorten labels for nicer plot
    short_labels = []
    for c in categories:
        if "Missing" in c: short_labels.append("Missing\nToken")
        elif "Invalid" in c: short_labels.append("Invalid\nToken")
        elif "Revoked" in c: short_labels.append("Revoked\nToken")
        elif "Wrong service" in c: short_labels.append("Unauthorized\nService")
        else: short_labels.append(c)
        
    blocked_pct = [ac[c]["rate_pct"] for c in categories]
    
    fig, ax = plt.subplots(figsize=(8, 5))
    bars = sns.barplot(x=short_labels, y=blocked_pct, ax=ax, color=sns.color_palette("Reds")[4])
    
    for bar in bars.patches:
        ax.annotate(f'{bar.get_height():.0f}%', 
                    (bar.get_x() + bar.get_width() / 2., bar.get_height()), 
                    ha='center', va='center', 
                    xytext=(0, 9), 
                    textcoords='offset points',
                    fontsize=12, fontweight='bold')

    ax.set_ylabel("Rejection Rate (%)", fontweight='bold')
    ax.set_title("Access Control Enforcement by Threat Vector", pad=20, fontweight='bold')
    ax.set_ylim(0, 115)
    
    plt.tight_layout()
    output_path = os.path.join(output_dir, "fig_security_access.png")
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"✅ Generated {output_path}")
    plt.close()

def plot_overall_summary(data, output_dir="."):
    # A summary radar chart or combined bar chart for 100% scores
    # We want to show: Proxy Success, Audit Coverage, Access Blocked, Secrets Protected
    
    metrics = ["Proxy\nRouting\nSuccess", "Audit Log\nCoverage", "Threat\nRejection", "Zero Secret\nExposure"]
    
    sr = data.get("success_rate", {}).get("rate_pct", 0)
    lc = data.get("log_coverage", {}).get("coverage_pct", 0)
    ac = data.get("access_control", {}).get("_overall", {}).get("rate_pct", 0)
    
    # Calculate secrets protected %
    cs = data.get("credential_security", {})
    clean = sum(1 for v in cs.values() if isinstance(v, dict) and v.get("clean"))
    cs_pct = (clean / len(cs) * 100) if cs else 0
    
    scores = [sr, lc, ac, cs_pct]
    
    fig, ax = plt.subplots(figsize=(8, 5))
    bars = sns.barplot(x=metrics, y=scores, ax=ax, palette="Greens_d")
    
    for bar in bars.patches:
        ax.annotate(f'{bar.get_height():.0f}%', 
                    (bar.get_x() + bar.get_width() / 2., bar.get_height()), 
                    ha='center', va='center', 
                    xytext=(0, 9), 
                    textcoords='offset points',
                    fontsize=12, fontweight='bold', color='black')

    ax.set_ylabel("Success Rate (%)", fontweight='bold')
    ax.set_title("IAM Gateway Reliability & Security Metrics", pad=20, fontweight='bold')
    ax.set_ylim(0, 115)
    
    plt.tight_layout()
    output_path = os.path.join(output_dir, "fig_summary_metrics.png")
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"✅ Generated {output_path}")
    plt.close()

def main():
    print("Loading benchmark data...")
    data = load_data()
    if not data:
        return
        
    print("Generating High-Resolution Figures for Publication...")
    plot_latency(data)
    plot_security_access(data)
    plot_overall_summary(data)
    print("\n🎉 All graphs generated successfully. Ready to paste into Word/LaTeX.")

if __name__ == "__main__":
    main()
