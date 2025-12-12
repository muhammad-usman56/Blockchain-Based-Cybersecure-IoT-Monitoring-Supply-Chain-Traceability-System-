#!/usr/bin/env python3
"""
Generate Matplotlib Graphs for IEEE Report
Creates publication-ready graphs for Temperature, Humidity, Gas Cost, and Latency
"""

import sys
import csv
from pathlib import Path
from datetime import datetime
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd

def load_data(csv_file):
    """Load sensor data from CSV file"""
    data = {
        'timestamps': [],
        'temperatures': [],
        'humidity': [],
        'gas_used': [],
        'latency': [],
        'reading_ids': []
    }
    
    if not csv_file.exists():
        print(f"❌ CSV file not found: {csv_file}")
        print("   Please run the IoT simulator first to generate data.")
        return None
    
    with open(csv_file, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                # Parse timestamp
                timestamp = datetime.fromisoformat(row['timestamp'])
                data['timestamps'].append(timestamp)
                
                # Parse numeric values
                data['temperatures'].append(float(row['temperature_c']))
                data['humidity'].append(float(row['humidity_pct']))
                data['gas_used'].append(int(row['gas_used']) if row['gas_used'] else 0)
                data['latency'].append(int(row['latency_ms']) if row['latency_ms'] else 0)
                data['reading_ids'].append(int(row['reading_id']))
            except (ValueError, KeyError) as e:
                print(f"⚠️  Skipping invalid row: {e}")
                continue
    
    print(f"✅ Loaded {len(data['timestamps'])} readings from CSV")
    return data

def create_temperature_graph(data, output_dir):
    """Create Temperature vs Time graph"""
    plt.figure(figsize=(12, 6))
    
    # Plot temperature
    plt.plot(data['timestamps'], data['temperatures'], 
             color='#e74c3c', linewidth=2, marker='o', markersize=4, label='Temperature')
    
    # Add safe range band
    plt.axhspan(2, 8, alpha=0.2, color='green', label='Safe Range (2-8°C)')
    
    # Add threshold lines
    plt.axhline(y=2, color='orange', linestyle='--', linewidth=1, alpha=0.7, label='Min Threshold')
    plt.axhline(y=8, color='orange', linestyle='--', linewidth=1, alpha=0.7, label='Max Threshold')
    
    # Formatting
    plt.xlabel('Time', fontsize=12, fontweight='bold')
    plt.ylabel('Temperature (°C)', fontsize=12, fontweight='bold')
    plt.title('IoT Temperature Monitoring - Medical Cold Chain Storage', 
              fontsize=14, fontweight='bold', pad=20)
    plt.grid(True, alpha=0.3, linestyle='--')
    plt.legend(loc='best', framealpha=0.9)
    
    # Format x-axis
    plt.gcf().autofmt_xdate()
    
    # Add annotations for violations
    for i, temp in enumerate(data['temperatures']):
        if temp < 2 or temp > 8:
            plt.annotate('⚠', xy=(data['timestamps'][i], temp), 
                        fontsize=12, color='red', ha='center')
    
    plt.tight_layout()
    
    output_file = output_dir / 'temperature_vs_time.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"✅ Saved: {output_file}")
    plt.close()

def create_humidity_graph(data, output_dir):
    """Create Humidity vs Time graph"""
    plt.figure(figsize=(12, 6))
    
    # Plot humidity
    plt.plot(data['timestamps'], data['humidity'], 
             color='#3498db', linewidth=2, marker='s', markersize=4, label='Humidity')
    
    # Add safe range band
    plt.axhspan(30, 60, alpha=0.2, color='green', label='Safe Range (30-60%)')
    
    # Add threshold lines
    plt.axhline(y=30, color='orange', linestyle='--', linewidth=1, alpha=0.7, label='Min Threshold')
    plt.axhline(y=60, color='orange', linestyle='--', linewidth=1, alpha=0.7, label='Max Threshold')
    
    # Formatting
    plt.xlabel('Time', fontsize=12, fontweight='bold')
    plt.ylabel('Relative Humidity (%)', fontsize=12, fontweight='bold')
    plt.title('IoT Humidity Monitoring - Medical Cold Chain Storage', 
              fontsize=14, fontweight='bold', pad=20)
    plt.grid(True, alpha=0.3, linestyle='--')
    plt.legend(loc='best', framealpha=0.9)
    
    # Format x-axis
    plt.gcf().autofmt_xdate()
    
    # Add annotations for violations
    for i, hum in enumerate(data['humidity']):
        if hum < 30 or hum > 60:
            plt.annotate('⚠', xy=(data['timestamps'][i], hum), 
                        fontsize=12, color='red', ha='center')
    
    plt.tight_layout()
    
    output_file = output_dir / 'humidity_vs_time.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"✅ Saved: {output_file}")
    plt.close()

def create_gas_cost_graph(data, output_dir):
    """Create Gas Cost vs Time graph"""
    plt.figure(figsize=(12, 6))
    
    # Filter out zero gas values
    valid_data = [(t, g) for t, g in zip(data['timestamps'], data['gas_used']) if g > 0]
    if not valid_data:
        print("⚠️  No gas data available")
        return
    
    timestamps, gas_values = zip(*valid_data)
    
    # Plot gas cost
    plt.plot(timestamps, gas_values, 
             color='#9b59b6', linewidth=2, marker='D', markersize=4, label='Gas Used')
    
    # Add average line
    avg_gas = sum(gas_values) / len(gas_values)
    plt.axhline(y=avg_gas, color='green', linestyle='--', linewidth=2, 
                alpha=0.7, label=f'Average: {int(avg_gas)} gas')
    
    # Formatting
    plt.xlabel('Time', fontsize=12, fontweight='bold')
    plt.ylabel('Gas Used (units)', fontsize=12, fontweight='bold')
    plt.title('Blockchain Transaction Gas Cost - IoT Data Recording', 
              fontsize=14, fontweight='bold', pad=20)
    plt.grid(True, alpha=0.3, linestyle='--')
    plt.legend(loc='best', framealpha=0.9)
    
    # Format x-axis
    plt.gcf().autofmt_xdate()
    
    plt.tight_layout()
    
    output_file = output_dir / 'gas_cost_vs_time.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"✅ Saved: {output_file}")
    plt.close()

def create_latency_graph(data, output_dir):
    """Create Blockchain Latency vs Time graph"""
    plt.figure(figsize=(12, 6))
    
    # Filter out zero latency values
    valid_data = [(t, l) for t, l in zip(data['timestamps'], data['latency']) if l > 0]
    if not valid_data:
        print("⚠️  No latency data available")
        return
    
    timestamps, latency_values = zip(*valid_data)
    
    # Plot latency
    plt.plot(timestamps, latency_values, 
             color='#e67e22', linewidth=2, marker='^', markersize=4, label='Latency')
    
    # Add average and max lines
    avg_latency = sum(latency_values) / len(latency_values)
    max_latency = max(latency_values)
    
    plt.axhline(y=avg_latency, color='green', linestyle='--', linewidth=2, 
                alpha=0.7, label=f'Average: {int(avg_latency)} ms')
    
    # Formatting
    plt.xlabel('Time', fontsize=12, fontweight='bold')
    plt.ylabel('Latency (milliseconds)', fontsize=12, fontweight='bold')
    plt.title('Blockchain Transaction Latency - IoT to Ledger Recording Time', 
              fontsize=14, fontweight='bold', pad=20)
    plt.grid(True, alpha=0.3, linestyle='--')
    plt.legend(loc='best', framealpha=0.9)
    
    # Format x-axis
    plt.gcf().autofmt_xdate()
    
    # Highlight high latency points
    threshold = avg_latency * 1.5
    for i, (t, l) in enumerate(zip(timestamps, latency_values)):
        if l > threshold:
            plt.annotate('⚠', xy=(t, l), fontsize=12, color='red', ha='center')
    
    plt.tight_layout()
    
    output_file = output_dir / 'latency_vs_time.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"✅ Saved: {output_file}")
    plt.close()

def create_combined_overview(data, output_dir):
    """Create a combined 4-panel overview graph"""
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
    
    # Temperature
    ax1.plot(data['timestamps'], data['temperatures'], color='#e74c3c', linewidth=2)
    ax1.axhspan(2, 8, alpha=0.2, color='green')
    ax1.set_ylabel('Temperature (°C)', fontweight='bold')
    ax1.set_title('Temperature Monitoring', fontweight='bold')
    ax1.grid(True, alpha=0.3)
    
    # Humidity
    ax2.plot(data['timestamps'], data['humidity'], color='#3498db', linewidth=2)
    ax2.axhspan(30, 60, alpha=0.2, color='green')
    ax2.set_ylabel('Humidity (%)', fontweight='bold')
    ax2.set_title('Humidity Monitoring', fontweight='bold')
    ax2.grid(True, alpha=0.3)
    
    # Gas Cost
    valid_gas = [(t, g) for t, g in zip(data['timestamps'], data['gas_used']) if g > 0]
    if valid_gas:
        times, gas = zip(*valid_gas)
        ax3.plot(times, gas, color='#9b59b6', linewidth=2)
        ax3.set_ylabel('Gas Used', fontweight='bold')
        ax3.set_title('Blockchain Gas Cost', fontweight='bold')
        ax3.grid(True, alpha=0.3)
    
    # Latency
    valid_latency = [(t, l) for t, l in zip(data['timestamps'], data['latency']) if l > 0]
    if valid_latency:
        times, latency = zip(*valid_latency)
        ax4.plot(times, latency, color='#e67e22', linewidth=2)
        ax4.set_ylabel('Latency (ms)', fontweight='bold')
        ax4.set_title('Blockchain Latency', fontweight='bold')
        ax4.grid(True, alpha=0.3)
    
    # Format all x-axes
    for ax in [ax1, ax2, ax3, ax4]:
        ax.tick_params(axis='x', rotation=45)
    
    plt.suptitle('IoT Blockchain Monitoring System - Comprehensive Overview', 
                 fontsize=16, fontweight='bold', y=0.995)
    
    plt.tight_layout()
    
    output_file = output_dir / 'combined_overview.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"✅ Saved: {output_file}")
    plt.close()

def generate_statistics_report(data, output_dir):
    """Generate a text statistics report"""
    report = []
    report.append("=" * 70)
    report.append("BLOCKCHAIN IoT MONITORING - STATISTICAL REPORT")
    report.append("=" * 70)
    report.append("")
    
    # Basic stats
    report.append(f"Total Readings: {len(data['timestamps'])}")
    report.append("")
    
    # Temperature stats
    temps = data['temperatures']
    report.append("TEMPERATURE STATISTICS:")
    report.append(f"  Average: {sum(temps)/len(temps):.2f}°C")
    report.append(f"  Min: {min(temps):.2f}°C")
    report.append(f"  Max: {max(temps):.2f}°C")
    violations = sum(1 for t in temps if t < 2 or t > 8)
    report.append(f"  Violations: {violations} ({violations/len(temps)*100:.1f}%)")
    report.append("")
    
    # Humidity stats
    hums = data['humidity']
    report.append("HUMIDITY STATISTICS:")
    report.append(f"  Average: {sum(hums)/len(hums):.2f}%")
    report.append(f"  Min: {min(hums):.2f}%")
    report.append(f"  Max: {max(hums):.2f}%")
    violations = sum(1 for h in hums if h < 30 or h > 60)
    report.append(f"  Violations: {violations} ({violations/len(hums)*100:.1f}%)")
    report.append("")
    
    # Blockchain stats
    valid_gas = [g for g in data['gas_used'] if g > 0]
    if valid_gas:
        report.append("BLOCKCHAIN PERFORMANCE:")
        report.append(f"  Avg Gas Used: {sum(valid_gas)/len(valid_gas):.0f} units")
        report.append(f"  Min Gas: {min(valid_gas)} units")
        report.append(f"  Max Gas: {max(valid_gas)} units")
    
    valid_latency = [l for l in data['latency'] if l > 0]
    if valid_latency:
        report.append(f"  Avg Latency: {sum(valid_latency)/len(valid_latency):.0f} ms")
        report.append(f"  Min Latency: {min(valid_latency)} ms")
        report.append(f"  Max Latency: {max(valid_latency)} ms")
    
    report.append("")
    report.append("=" * 70)
    
    # Save report
    output_file = output_dir / 'statistics_report.txt'
    with open(output_file, 'w') as f:
        f.write('\n'.join(report))
    
    print(f"✅ Saved: {output_file}")
    print("\n" + '\n'.join(report))

def main():
    """Main function"""
    print("\n" + "="*70)
    print("📊 GENERATING MATPLOTLIB GRAPHS FOR IEEE REPORT")
    print("="*70 + "\n")
    
    # Setup paths
    base_dir = Path(__file__).parent.parent
    csv_file = base_dir / "iot-sim" / "data" / "sensor_readings.csv"
    output_dir = Path(__file__).parent / "graphs"
    output_dir.mkdir(exist_ok=True)
    
    print(f"📂 Input CSV: {csv_file}")
    print(f"📂 Output directory: {output_dir}\n")
    
    # Load data
    data = load_data(csv_file)
    if not data or len(data['timestamps']) == 0:
        print("\n❌ No data available. Please run the IoT simulator first.")
        print("   Run: python3 iot-sim/simulate.py")
        return
    
    # Generate graphs
    print("\n📈 Generating graphs...")
    create_temperature_graph(data, output_dir)
    create_humidity_graph(data, output_dir)
    create_gas_cost_graph(data, output_dir)
    create_latency_graph(data, output_dir)
    create_combined_overview(data, output_dir)
    
    # Generate statistics report
    print("\n📊 Generating statistics report...")
    generate_statistics_report(data, output_dir)
    
    print("\n" + "="*70)
    print("✅ ALL GRAPHS GENERATED SUCCESSFULLY!")
    print("="*70)
    print(f"\n📁 Graphs saved to: {output_dir}")
    print("\nGenerated files:")
    print("  • temperature_vs_time.png")
    print("  • humidity_vs_time.png")
    print("  • gas_cost_vs_time.png")
    print("  • latency_vs_time.png")
    print("  • combined_overview.png")
    print("  • statistics_report.txt")
    print("\n✨ Ready for IEEE technical report!\n")

if __name__ == "__main__":
    main()

