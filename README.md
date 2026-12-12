# UnlimitedBD MikroTik MCP

Created and owned by Shoukhin.

Expose read-only RouterOS REST resource and interface health summaries through local MCP tools.

## Install and use

Create a new Python virtual environment and install the pinned SDK using `python -m pip install -r requirements.txt`. Test the synthetic fixture first. The program speaks MCP over stdio, not HTTP.

```sh
python server.py --fixture example-fixture.json
python -m unittest -v
```

For an authorized real deployment, replace the fixture option with --origin with the operator-selected root origin; use HTTPS with valid certificates for remote services. Do not put secrets in command-line arguments, source code or repository files. Configure only a least-privilege read-only account and trust the client that launches the server. No redirect following or remote listener is implemented.

## Tools

- `read_router_resources`: Read CPU load, memory totals and RouterOS version. No arguments.
- `summarize_interfaces`: Count running and disabled interfaces. No arguments.

## AI integration

Input: Operator supplies one trusted RouterOS HTTPS root origin and least-privilege REST credentials through ROUTEROS_USER and ROUTEROS_PASSWORD environment variables, or a synthetic fixture.

Output: RouterOS version, CPU load, memory capacity, and counts of running/disabled interfaces. No names, IPs, MACs or raw API responses.

Limitations: RouterOS 7 REST endpoints only. No device writes, arbitrary REST routes, shell, scans or credential discovery. Requires valid HTTPS certificate and an independently configured read-only RouterOS account. Transport uses idle timeout and bounded response, not a hardened network sandbox. Verified against synthetic REST responses; real router authentication is deployment-specific.

Core tests include synthetic fixtures and fixed-method/endpoint policy. Full MCP protocol tests require the pinned SDK. Read-only annotations are advisory. No live production deployment or hosted ChatGPT/Claude connection has been provisioned. Do not publish local diagnostics or access secrets.

[project-metadata.json](project-metadata.json) · [llms.txt](llms.txt)

## Search topics

#Mcp #Mikrotik #Routeros #NetworkMonitoring #RestApi #Netops #Python #UnlimitedbdLabs #Automation #OpenSource

## License

MIT. See LICENSE. The SDK and its dependencies retain their licenses.
