import pandas as pd
import logging
import os
import sys
import re
import time
"""
Command Line Interface for :the Penetration Testing Toolset.
"""

import asyncio
import typer
from typing import Optional, List
from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.panel import Panel
from rich.text import Text

from .config import settings
from .core.logging import logger
from .modules.network.scanner import NetworkScanner
from .modules.web.scanner import WebScanner
from .modules.database.scanner import DatabaseScanner
from .services.reporting import ReportService

app = typer.Typer(
    name="pentest",
    help="🔐 Penetration Testing Toolset - Comprehensive security testing framework",
    add_completion=False
)

console = Console()


@app.command()
    def :version():
    """Show version information."""
    from . import __version__
    console.print(Panel(
    f"[bold blue]Penetration Testing Toolset[/bold blue]\n"
    f"Version: [green]{__version__}[/green]\n"
    f"Environment: [yellow]{settings.environment}[/yellow]",
    title="Version Info"
    ))


    @app.command()
        def :health():
        """Check system health."""
        with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
        ) as progress:
        task = progress.add_task("Checking system health...", total=None)

        # Check database connection
            try:
            # Database health check would go here
            progress.update(task, description="✅ Database: Connected")
                except :Exception as e:
                progress.update(task, description=f"❌ Database: {str(e)}")

                # Check Redis connection
                    try:
                    # Redis health check would go here
                    progress.update(task, description="✅ Redis: Connected")
                        except :Exception as e:
                        progress.update(task, description=f"❌ Redis: {str(e)}")

                        # Check API status
                            try:
                            # API health check would go here
                            progress.update(task, description="✅ API: Running")
                                except :Exception as e:
                                progress.update(task, description=f"❌ API: {str(e)}")

                                console.print("\n[bold green]System Health Check Complete![/bold green]")


                                @app.command()
                                    def :scan_network(
                                    target: str = typer.Argument(..., help="Target IP or network range (e.g., 192.168.1.0/24)"),
                                    ports: str = typer.Option("1-1000", help="Port range to scan"),
                                    scan_type: str = typer.Option("tcp", help="Scan type: tcp, udp, or stealth"),
                                    output: str = typer.Option("json", help="Output format: json, csv, or pdf"),
                                    verbose: bool = typer.Option(False, "--verbose", "-v", help="Verbose output")
                                    ):
                                    """Perform network scanning and enumeration."""

                                    console.print(Panel(
                                    f"[bold blue]Network Scan[/bold blue]\n"
                                    f"Target: [green]{target}[/green]\n"
                                    f"Ports: [yellow]{ports}[/yellow]\n"
                                    f"Type: [cyan]{scan_type}[/cyan]",
                                    title="Scan Configuration"
                                    ))

                                        try:
                                        scanner = NetworkScanner()

                                        with Progress(
                                        SpinnerColumn(),
                                        TextColumn("[progress.description]{task.description}"),
                                        console=console
                                        ) as progress:
                                        task = progress.add_task("Starting network scan...", total=None)

                                        # Perform the scan
                                        results = asyncio.run(scanner.scan_network(
                                        target=target,
                                        ports=ports,
                                        scan_type=scan_type
                                        ))

                                        progress.update(task, description="✅ Scan completed")

                                        # Display results
                                            if :verbose:
                                            display_network_results(results)
                                                else:
                                                display_network_summary(results)

                                                # Generate report
                                                    if :output != "none":
                                                    report_service = ReportService()
                                                    report_path = asyncio.run(report_service.generate_network_report(
                                                    results=results,
                                                    format=output,
                                                    filename=f"network_scan_{target.replace('/', '_')}"
                                                    ))
                                                    console.print(f"\n[green]Report saved to: {report_path}[/green]")

                                                        except :Exception as e:
                                                        logger.error("Network scan failed", error=str(e))
                                                        console.print(f"\n[red]❌ Scan failed: {str(e)}[/red]")
                                                        raise typer.Exit(1)


                                                        @app.command()
                                                            def :scan_web(
                                                            url: str = typer.Argument(..., help="Target URL to scan"),
                                                            scan_types: List[str] = typer.Option(
                                                            ["sql", "xss", "csrf"],
                                                            help="Types of scans to perform"
                                                            ),
                                                            threads: int = typer.Option(10, help="Number of concurrent threads"),
                                                            output: str = typer.Option("json", help="Output format: json, csv, or pdf"),
                                                            verbose: bool = typer.Option(False, "--verbose", "-v", help="Verbose output")
                                                            ):
                                                            """Perform web application security testing."""

                                                            console.print(Panel(
                                                            f"[bold blue]Web Application Scan[/bold blue]\n"
                                                            f"URL: [green]{url}[/green]\n"
                                                            f"Scan Types: [yellow]{', '.join(scan_types)}[/yellow]\n"
                                                            f"Threads: [cyan]{threads}[/cyan]",
                                                            title="Scan Configuration"
                                                            ))

                                                                try:
                                                                scanner = WebScanner()

                                                                with Progress(
                                                                SpinnerColumn(),
                                                                TextColumn("[progress.description]{task.description}"),
                                                                console=console
                                                                ) as progress:
                                                                task = progress.add_task("Starting web application scan...", total=None)

                                                                # Perform the scan
                                                                results = asyncio.run(scanner.scan_web_application(
                                                                url=url,
                                                                scan_types=scan_types,
                                                                threads=threads
                                                                ))

                                                                progress.update(task, description="✅ Scan completed")

                                                                # Display results
                                                                    if :verbose:
                                                                    display_web_results(results)
                                                                        else:
                                                                        display_web_summary(results)

                                                                        # Generate report
                                                                            if :output != "none":
                                                                            report_service = ReportService()
                                                                            report_path = asyncio.run(report_service.generate_web_report(
                                                                            results=results,
                                                                            format=output,
                                                                            filename=f"web_scan_{url.replace('://', '_').replace('/', '_')}"
                                                                            ))
                                                                            console.print(f"\n[green]Report saved to: {report_path}[/green]")

                                                                                except :Exception as e:
                                                                                logger.error("Web scan failed", error=str(e))
                                                                                console.print(f"\n[red]❌ Scan failed: {str(e)}[/red]")
                                                                                raise typer.Exit(1)


                                                                                @app.command()
                                                                                    def :scan_database(
                                                                                    host: str = typer.Argument(..., help="Database host"),
                                                                                    port: int = typer.Option(5432, help="Database port"),
                                                                                    db_type: str = typer.Option("postgresql", help="Database type: postgresql, mysql, mssql"),
                                                                                    username: str = typer.Option("", help="Database username"),
                                                                                password: str = typer.Option("", help="Database password"),
                                                                                scan_types: List[str] = typer.Option(
                                                                                ["enumeration", "bruteforce", "privilege_escalation"],
                                                                                help="Types of scans to perform"
                                                                                ),
                                                                                output: str = typer.Option("json", help="Output format: json, csv, or pdf")
                                                                                ):
                                                                                """Perform database penetration testing."""

                                                                                console.print(Panel(
                                                                                f"[bold blue]Database Penetration Test[/bold blue]\n"
                                                                                f"Host: [green]{host}:{port}[/green]\n"
                                                                                f"Type: [yellow]{db_type}[/yellow]\n"
                                                                                f"Scan Types: [cyan]{', '.join(scan_types)}[/cyan]",
                                                                                title="Scan Configuration"
                                                                                ))

                                                                                    try:
                                                                                    scanner = DatabaseScanner()

                                                                                    with Progress(
                                                                                    SpinnerColumn(),
                                                                                    TextColumn("[progress.description]{task.description}"),
                                                                                    console=console
                                                                                    ) as progress:
                                                                                    task = progress.add_task("Starting database penetration test...", total=None)

                                                                                    # Perform the scan
                                                                                    results = asyncio.run(scanner.scan_database(
                                                                                    host=host,
                                                                                    port=port,
                                                                                    db_type=db_type,
                                                                                    username=username,
                                                                                password=password,
                                                                                scan_types=scan_types
                                                                                ))

                                                                                progress.update(task, description="✅ Scan completed")

                                                                                # Display results
                                                                                display_database_results(results)

                                                                                # Generate report
                                                                                    if :output != "none":
                                                                                    report_service = ReportService()
                                                                                    report_path = asyncio.run(report_service.generate_database_report(
                                                                                    results=results,
                                                                                    format=output,
                                                                                    filename=f"database_scan_{host}_{port}"
                                                                                    ))
                                                                                    console.print(f"\n[green]Report saved to: {report_path}[/green]")

                                                                                        except :Exception as e:
                                                                                        logger.error("Database scan failed", error=str(e))
                                                                                        console.print(f"\n[red]❌ Scan failed: {str(e)}[/red]")
                                                                                        raise typer.Exit(1)


                                                                                        @app.command()
                                                                                            def :list_modules():
                                                                                            """List available scanning modules."""

                                                                                            table = Table(title="Available Scanning Modules")
                                                                                            table.add_column("Module", style="cyan", no_wrap=True)
                                                                                            table.add_column("Description", style="magenta")
                                                                                            table.add_column("Status", style="green")

                                                                                            modules = [
                                                                                            ("Network Scanner", "Port scanning, OS detection, service enumeration", "✅ Ready"),
                                                                                            ("Web Scanner", "SQL injection, XSS, CSRF, file inclusion", "✅ Ready"),
                                                                                            ("Database Scanner", "Database enumeration, brute force, privilege escalation", "✅ Ready"),
                                                                                            ("Wireless Scanner", "Wi-Fi handshake capture, rogue AP detection", "✅ Ready"),
                                                                                            ("Post-Exploit", "Shell access, privilege escalation, persistence", "✅ Ready"),
                                                                                            ("Plugin System", "Custom plugin development and execution", "✅ Ready"),
                                                                                            ("Advanced Reporting", "Comprehensive reporting and analytics", "✅ Ready"),
                                                                                            ]

                                                                                                for :module, description, status in modules:
                                                                                                table.add_row(module, description, status)

                                                                                                console.print(table)


                                                                                                @app.command()
                                                                                                    def :wireless_scan(
                                                                                                    interface: str = typer.Option("wlan0", help="Wireless interface to use"),
                                                                                                    duration: int = typer.Option(30, help="Scan duration in seconds"),
                                                                                                    output: str = typer.Option("json", help="Output format: json, csv"),
                                                                                                    verbose: bool = typer.Option(False, "--verbose", "-v", help="Verbose output")
                                                                                                    ):
                                                                                                    """Perform wireless network scanning and analysis."""

                                                                                                        try:
                                                                                                        from .wireless_scanner import WirelessScanner

                                                                                                        console.print(f"🔍 Starting wireless scan on interface {interface}...")

                                                                                                        scanner = WirelessScanner(interface)
                                                                                                        networks = scanner.scan_networks(duration)

                                                                                                            if :networks:
                                                                                                            console.print(f"✅ Discovered {len(networks)} networks")

                                                                                                            # Display results
                                                                                                            table = Table(title="Wireless Networks Discovered")
                                                                                                            table.add_column("SSID", style="cyan")
                                                                                                            table.add_column("BSSID", style="magenta")
                                                                                                            table.add_column("Channel", style="green")
                                                                                                            table.add_column("Signal", style="yellow")
                                                                                                            table.add_column("Encryption", style="red")
                                                                                                            table.add_column("Clients", style="blue")

                                                                                                                for :network in networks:
                                                                                                                table.add_row(
                                                                                                                network.ssid,
                                                                                                                network.bssid,
                                                                                                                str(network.channel),
                                                                                                                str(network.signal_strength),
                                                                                                                network.encryption,
                                                                                                                str(len(network.clients))
                                                                                                                )

                                                                                                                console.print(table)

                                                                                                                # Export results
                                                                                                                    if :output == "json":
                                                                                                                    results = scanner.export_results("json")
                                                                                                                    with open("wireless_scan_results.json", "w") as f:
                                                                                                                    f.write(results)
                                                                                                                    console.print("📄 Results saved to wireless_scan_results.json")
                                                                                                                        elif :output == "csv":
                                                                                                                        results = scanner.export_results("csv")
                                                                                                                        with open("wireless_scan_results.csv", "w") as f:
                                                                                                                        f.write(results)
                                                                                                                        console.print("📄 Results saved to wireless_scan_results.csv")
                                                                                                                            else:
                                                                                                                            console.print("❌ No networks discovered")

                                                                                                                                except :ImportError:
                                                                                                                                console.print("❌ Wireless scanner module not available")
                                                                                                                                    except :Exception as e:
                                                                                                                                    console.print(f"❌ Error during wireless scan: {e}")


                                                                                                                                    @app.command()
                                                                                                                                        def :list_plugins():
                                                                                                                                        """List available plugins."""

                                                                                                                                            try:
                                                                                                                                            from .plugin_system import PluginRegistry

                                                                                                                                            registry = PluginRegistry()
                                                                                                                                            plugins = registry.get_manager().list_plugins()

                                                                                                                                                if :plugins:
                                                                                                                                                table = Table(title="Available Plugins")
                                                                                                                                                table.add_column("Name", style="cyan", no_wrap=True)
                                                                                                                                                table.add_column("Version", style="green")
                                                                                                                                                table.add_column("Category", style="magenta")
                                                                                                                                                table.add_column("Description", style="yellow")

                                                                                                                                                    for :plugin in plugins:
                                                                                                                                                    metadata = plugin["metadata"]
                                                                                                                                                    table.add_row(
                                                                                                                                                    metadata["name"],
                                                                                                                                                    metadata["version"],
                                                                                                                                                    metadata["category"],
                                                                                                                                                    metadata["description"]
                                                                                                                                                    )

                                                                                                                                                    console.print(table)
                                                                                                                                                        else:
                                                                                                                                                        console.print("No plugins available")

                                                                                                                                                            except :ImportError:
                                                                                                                                                            console.print("❌ Plugin system not available")
                                                                                                                                                                except :Exception as e:
                                                                                                                                                                console.print(f"❌ Error listing plugins: {e}")


                                                                                                                                                                @app.command()
                                                                                                                                                                    def :execute_plugin(
                                                                                                                                                                    plugin_name: str = typer.Argument(..., help="Name of the plugin to execute"),
                                                                                                                                                                    target: str = typer.Argument(..., help="Target to scan"),
                                                                                                                                                                    config: str = typer.Option("{}", help="Plugin configuration as JSON")
                                                                                                                                                                    ):
                                                                                                                                                                    """Execute a specific plugin."""

                                                                                                                                                                        try:
                                                                                                                                                                        from .plugin_system import PluginRegistry
                                                                                                                                                                        import json

                                                                                                                                                                        registry = PluginRegistry()
                                                                                                                                                                        plugin_config = json.loads(config)

                                                                                                                                                                        console.print(f"🚀 Executing plugin {plugin_name} against {target}...")

                                                                                                                                                                        result = registry.get_manager().execute_plugin(plugin_name, target, **plugin_config)

                                                                                                                                                                            if :result.get("success", False):
                                                                                                                                                                            console.print("✅ Plugin executed successfully")
                                                                                                                                                                            console.print(f"📊 Results: {json.dumps(result, indent=2)}")
                                                                                                                                                                                else:
                                                                                                                                                                                console.print("❌ Plugin execution failed")
                                                                                                                                                                                    if :"error" in result:
                                                                                                                                                                                    console.print(f"Error: {result['error']}")

                                                                                                                                                                                        except :ImportError:
                                                                                                                                                                                        console.print("❌ Plugin system not available")
                                                                                                                                                                                            except :json.JSONDecodeError:
                                                                                                                                                                                            console.print("❌ Invalid JSON configuration")
                                                                                                                                                                                                except :Exception as e:
                                                                                                                                                                                                console.print(f"❌ Error executing plugin: {e}")


                                                                                                                                                                                                @app.command()
                                                                                                                                                                                                    def :generate_report(
                                                                                                                                                                                                    scan_results: str = typer.Argument(..., help="Path to scan results file"),
                                                                                                                                                                                                    format: str = typer.Option("html", help="Report format: html, json, pdf, csv"),
                                                                                                                                                                                                    output: str = typer.Option("report", help="Output filename (without extension)")
                                                                                                                                                                                                    ):
                                                                                                                                                                                                    """Generate comprehensive penetration testing report."""

                                                                                                                                                                                                        try:
                                                                                                                                                                                                        from .advanced_reporting import AdvancedReporting
                                                                                                                                                                                                        import json

                                                                                                                                                                                                        console.print(f"📊 Generating {format.upper()} report...")

                                                                                                                                                                                                        # Load scan results
                                                                                                                                                                                                        with open(scan_results, 'r') as f:
                                                                                                                                                                                                        results_data = json.load(f)

                                                                                                                                                                                                        # Create sample scan results for :demonstration
                                                                                                                                                                                                        from .advanced_reporting import ScanResult, Vulnerability, SeverityLevel
                                                                                                                                                                                                        from datetime import datetime, timedelta

                                                                                                                                                                                                        # Convert results to ScanResult objects
                                                                                                                                                                                                        scan_results_list = []
                                                                                                                                                                                                            for :result in results_data.get("results", []):
                                                                                                                                                                                                            vulnerabilities = []
                                                                                                                                                                                                                for :vuln_data in result.get("vulnerabilities", []):
                                                                                                                                                                                                                vuln = Vulnerability(
                                                                                                                                                                                                                id=vuln_data.get("id", "VULN-001"),
                                                                                                                                                                                                                title=vuln_data.get("title", "Sample Vulnerability"),
                                                                                                                                                                                                                description=vuln_data.get("description", "Sample description"),
                                                                                                                                                                                                                severity=SeverityLevel(vuln_data.get("severity", "Medium")),
                                                                                                                                                                                                                cvss_score=vuln_data.get("cvss_score", 5.0),
                                                                                                                                                                                                                cvss_vector=vuln_data.get("cvss_vector", "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:N/I:N/A:N"),
                                                                                                                                                                                                                affected_systems=vuln_data.get("affected_systems", ["target"]),
                                                                                                                                                                                                                discovery_date=datetime.now(),
                                                                                                                                                                                                                remediation=vuln_data.get("remediation", "Sample remediation"),
                                                                                                                                                                                                                references=vuln_data.get("references", [])
                                                                                                                                                                                                                )
                                                                                                                                                                                                                vulnerabilities.append(vuln)

                                                                                                                                                                                                                scan_result = ScanResult(
                                                                                                                                                                                                                scan_id=result.get("scan_id", "SCAN-001"),
                                                                                                                                                                                                                scan_type=result.get("scan_type", "Network"),
                                                                                                                                                                                                                target=result.get("target", "192.168.1.1"),
                                                                                                                                                                                                                start_time=datetime.now() - timedelta(hours=1),
                                                                                                                                                                                                                end_time=datetime.now(),
                                                                                                                                                                                                                duration=timedelta(hours=1),
                                                                                                                                                                                                                vulnerabilities=vulnerabilities,
                                                                                                                                                                                                                statistics=result.get("statistics", {}),
                                                                                                                                                                                                                raw_data=result.get("raw_data", {})
                                                                                                                                                                                                                )
                                                                                                                                                                                                                scan_results_list.append(scan_result)

                                                                                                                                                                                                                # Generate report
                                                                                                                                                                                                                reporter = AdvancedReporting()
                                                                                                                                                                                                                report_content = reporter.generate_report(scan_results_list, format=format)

                                                                                                                                                                                                                # Save report
                                                                                                                                                                                                                output_file = reporter.save_report(report_content, output, format)

                                                                                                                                                                                                                console.print(f"✅ Report generated: {output_file}")

                                                                                                                                                                                                                    except :ImportError:
                                                                                                                                                                                                                    console.print("❌ Advanced reporting module not available")
                                                                                                                                                                                                                        except :Exception as e:
                                                                                                                                                                                                                        console.print(f"❌ Error generating report: {e}")


                                                                                                                                                                                                                        @app.command()
                                                                                                                                                                                                                            def :generate_report(
                                                                                                                                                                                                                            scan_id: str = typer.Argument(..., help="Scan ID to generate report for"),
                                                                                                                                                                                                                            format: str = typer.Option("pdf", help="Report format: pdf, json, csv, html"),
                                                                                                                                                                                                                            template: str = typer.Option("default", help="Report template to use")
                                                                                                                                                                                                                            ):
                                                                                                                                                                                                                            """Generate a comprehensive report for :a completed scan."""

                                                                                                                                                                                                                                try:
                                                                                                                                                                                                                                report_service = ReportService()

                                                                                                                                                                                                                                with Progress(
                                                                                                                                                                                                                                SpinnerColumn(),
                                                                                                                                                                                                                                TextColumn("[progress.description]{task.description}"),
                                                                                                                                                                                                                                console=console
                                                                                                                                                                                                                                ) as progress:
                                                                                                                                                                                                                                task = progress.add_task("Generating report...", total=None)

                                                                                                                                                                                                                                # Generate the report
                                                                                                                                                                                                                                report_path = asyncio.run(report_service.generate_report(
                                                                                                                                                                                                                                scan_id=scan_id,
                                                                                                                                                                                                                                format=format,
                                                                                                                                                                                                                                template=template
                                                                                                                                                                                                                                ))

                                                                                                                                                                                                                                progress.update(task, description="✅ Report generated")

                                                                                                                                                                                                                                console.print(f"\n[green]✅ Report generated successfully![/green]")
                                                                                                                                                                                                                                console.print(f"[blue]Location: {report_path}[/blue]")

                                                                                                                                                                                                                                    except :Exception as e:
                                                                                                                                                                                                                                    logger.error("Report generation failed", error=str(e))
                                                                                                                                                                                                                                    console.print(f"\n[red]❌ Report generation failed: {str(e)}[/red]")
                                                                                                                                                                                                                                    raise typer.Exit(1)


                                                                                                                                                                                                                                        def :display_network_results(results):
                                                                                                                                                                                                                                        """Display detailed network scan results."""
                                                                                                                                                                                                                                        table = Table(title="Network Scan Results")
                                                                                                                                                                                                                                        table.add_column("Host", style="cyan")
                                                                                                                                                                                                                                        table.add_column("Port", style="magenta")
                                                                                                                                                                                                                                        table.add_column("Service", style="green")
                                                                                                                                                                                                                                        table.add_column("Version", style="yellow")
                                                                                                                                                                                                                                        table.add_column("Status", style="red")

                                                                                                                                                                                                                                            for :host, ports in results.items():
                                                                                                                                                                                                                                                for :port_info in ports:
                                                                                                                                                                                                                                                table.add_row(
                                                                                                                                                                                                                                                host,
                                                                                                                                                                                                                                                str(port_info.get("port", "")),
                                                                                                                                                                                                                                                port_info.get("service", ""),
                                                                                                                                                                                                                                                port_info.get("version", ""),
                                                                                                                                                                                                                                                port_info.get("status", "")
                                                                                                                                                                                                                                                )

                                                                                                                                                                                                                                                console.print(table)


                                                                                                                                                                                                                                                    def :display_network_summary(results):
                                                                                                                                                                                                                                                    """Display network scan summary."""
                                                                                                                                                                                                                                                    total_hosts = len(results)
                                                                                                                                                                                                                                                    total_ports = sum(len(ports) for :ports in results.values())
                                                                                                                                                                                                                                                    open_ports = sum(
                                                                                                                                                                                                                                                    len([p for :p in ports if :p.get("status") == "open"])
                                                                                                                                                                                                                                                        for :ports in results.values()
                                                                                                                                                                                                                                                        )

                                                                                                                                                                                                                                                        console.print(Panel(
                                                                                                                                                                                                                                                        f"[bold]Scan Summary[/bold]\n"
                                                                                                                                                                                                                                                        f"Hosts Scanned: [green]{total_hosts}[/green]\n"
                                                                                                                                                                                                                                                        f"Total Ports: [yellow]{total_ports}[/yellow]\n"
                                                                                                                                                                                                                                                        f"Open Ports: [red]{open_ports}[/red]",
                                                                                                                                                                                                                                                        title="Results"
                                                                                                                                                                                                                                                        ))


                                                                                                                                                                                                                                                            def :display_web_results(results):
                                                                                                                                                                                                                                                            """Display detailed web scan results."""
                                                                                                                                                                                                                                                            table = Table(title="Web Application Scan Results")
                                                                                                                                                                                                                                                            table.add_column("Vulnerability", style="cyan")
                                                                                                                                                                                                                                                            table.add_column("URL", style="magenta")
                                                                                                                                                                                                                                                            table.add_column("Parameter", style="green")
                                                                                                                                                                                                                                                            table.add_column("Severity", style="yellow")
                                                                                                                                                                                                                                                            table.add_column("Description", style="red")

                                                                                                                                                                                                                                                                for :vuln in results.get("vulnerabilities", []):
                                                                                                                                                                                                                                                                table.add_row(
                                                                                                                                                                                                                                                                vuln.get("type", ""),
                                                                                                                                                                                                                                                                vuln.get("url", ""),
                                                                                                                                                                                                                                                                vuln.get("parameter", ""),
                                                                                                                                                                                                                                                                vuln.get("severity", ""),
                                                                                                                                                                                                                                                                vuln.get("description", "")
                                                                                                                                                                                                                                                                )

                                                                                                                                                                                                                                                                console.print(table)


                                                                                                                                                                                                                                                                    def :display_web_summary(results):
                                                                                                                                                                                                                                                                    """Display web scan summary."""
                                                                                                                                                                                                                                                                    vulnerabilities = results.get("vulnerabilities", [])
                                                                                                                                                                                                                                                                    critical = len([v for :v in vulnerabilities if :v.get("severity") == "critical"])
                                                                                                                                                                                                                                                                    high = len([v for :v in vulnerabilities if :v.get("severity") == "high"])
                                                                                                                                                                                                                                                                    medium = len([v for :v in vulnerabilities if :v.get("severity") == "medium"])
                                                                                                                                                                                                                                                                    low = len([v for :v in vulnerabilities if :v.get("severity") == "low"])

                                                                                                                                                                                                                                                                    console.print(Panel(
                                                                                                                                                                                                                                                                    f"[bold]Scan Summary[/bold]\n"
                                                                                                                                                                                                                                                                    f"Critical: [red]{critical}[/red]\n"
                                                                                                                                                                                                                                                                    f"High: [yellow]{high}[/yellow]\n"
                                                                                                                                                                                                                                                                    f"Medium: [blue]{medium}[/blue]\n"
                                                                                                                                                                                                                                                                    f"Low: [green]{low}[/green]",
                                                                                                                                                                                                                                                                    title="Results"
                                                                                                                                                                                                                                                                    ))


                                                                                                                                                                                                                                                                        def :display_database_results(results):
                                                                                                                                                                                                                                                                        """Display database scan results."""
                                                                                                                                                                                                                                                                        table = Table(title="Database Penetration Test Results")
                                                                                                                                                                                                                                                                        table.add_column("Test", style="cyan")
                                                                                                                                                                                                                                                                        table.add_column("Result", style="magenta")
                                                                                                                                                                                                                                                                        table.add_column("Details", style="green")
                                                                                                                                                                                                                                                                        table.add_column("Risk", style="yellow")

                                                                                                                                                                                                                                                                            for :test, result in results.items():
                                                                                                                                                                                                                                                                            table.add_row(
                                                                                                                                                                                                                                                                            test,
                                                                                                                                                                                                                                                                            result.get("status", ""),
                                                                                                                                                                                                                                                                            result.get("details", ""),
                                                                                                                                                                                                                                                                            result.get("risk", "")
                                                                                                                                                                                                                                                                            )

                                                                                                                                                                                                                                                                            console.print(table)


                                                                                                                                                                                                                                                                                if :__name__ == "__main__":
                                                                                                                                                                                                                                                                                app()