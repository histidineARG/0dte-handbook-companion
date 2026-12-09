# TWS, IB Gateway and optional IBC: read-only Paper setup

Use this guide with [Notebook 02](../notebooks/connectivity/02_readonly_tws_quotes_greeks.ipynb) and the [read-only implementation/evidence notes](READ_ONLY_TWS.md). It configures a **Paper market-data learning session**, never order execution. Manual TWS/Gateway startup is sufficient; IBC is optional. These instructions do not install or change software on your behalf.

## 1. Choose and install a broker application

TWS gives you the full desktop interface for inspecting contracts and quotes. IB Gateway provides the API connection with a smaller application interface. You need one for this notebook, not both. Obtain its installer from [IBKR's official platform downloads](https://www.interactivebrokers.com/en/trading/trading-platforms.php), following the [IBKR installation lesson](https://www.interactivebrokers.com/campus/trading-lessons/installing-configuring-tws-for-the-api/). Choose the installer for Windows, macOS or Linux and follow its platform prompts. Record your application build number. No broker installer, Java runtime or API binary is redistributed here.

Open the application manually, choose **Paper**, and complete authentication yourself. Check the Paper indicator in the actual UI. If another brokerage session is already active, stop and resolve the conflict yourself; do not terminate or take over a live login. Use a separate Paper settings directory/profile and port when appropriate. Never reuse live settings as an unattended shortcut.

## 2. Configure the Paper API manually

1. In TWS, open Global Configuration → API → Settings. In Gateway, use Configure → Settings → API → Settings; labels can vary by build.
2. Enable socket clients where that option is shown.
3. **Keep Read-Only API checked.** General-purpose order tutorials may tell you to clear it; this lesson intentionally leaves it enabled.
4. Note the actual socket port. Common Paper defaults are TWS **7497** and Gateway **4002**, but a port is only a setting, not evidence of the account type.
5. Keep access local. If your build provides a localhost-only option, retain it. Do not expose the API port to the public internet or auto-accept unknown clients.
6. Apply the settings in the Paper instance and verify the checkbox remains checked. Do not change a live instance, master-client settings or permissions to make this lesson work.

See [IBKR's configuration reference](https://www.interactivebrokers.com/support/faq/content/configure-tws-ib-gateway-api-28236629) for menu locations. Its general order-enabled example differs from this deliberately read-only configuration. [IBKR's initial setup reference](https://interactivebrokers.github.io/tws-api/initial_setup.html) explains configurable ports and Read-Only behavior.

## 3. Prepare Python, then open the notebook

Use Python 3.12. Keep the virtual environment outside the source folder. From a pristine download:

```bash
python3 -m venv ../ed2-reader-venv
```

Activate it: macOS/Linux use `source ../ed2-reader-venv/bin/activate`; Windows PowerShell uses `..\ed2-reader-venv\Scripts\Activate.ps1` under your normal execution policy. Then:

```bash
python -m pip install -r requirements-tested.txt
python -B tools/validate_offline_release.py --tests
jupyter lab notebooks/connectivity/02_readonly_tws_quotes_greeks.ipynb
```

Validation remains offline. In the notebook, first leave all connection flags false and inspect the clearly labeled synthetic schema. To query your Paper session, confirm the UI, match the port, choose a spare **nonzero, non-master** client ID, and explicitly enable its three confirmation flags. Client ID 0 is rejected. Remote readers can use a separately prepared local SSH tunnel; this repository does not provide a remote-login or firewall-change script.

The result may contain delayed, frozen or missing data. Do not infer availability from the TWS screen. Check per-request observed data type, independent quotes, model computation tick type and UTC callback receipt times. A delayed request does not establish exact quote age. No data subscription purchase or regulatory snapshot is requested by the notebook.

## 4. Optional IBC setup

**Maintenance status checked December 9, 2026:** [IbcAlpha/IBC](https://github.com/IbcAlpha/IBC) was retired and archived on September 1, 2026. Treat it as an optional historical tool, not an actively maintained prerequisite or a recommended unattended service. Future TWS/Gateway compatibility is not assured. Use manual startup if you do not need it.

If you elect to evaluate it, obtain the appropriate Windows/macOS/Linux release from [upstream releases](https://github.com/IbcAlpha/IBC/releases) and follow the [upstream user guide](https://github.com/IbcAlpha/IBC/blob/master/userguide.md). Keep the downloaded package separate from this companion. IBC's upstream instructions require offline/non-self-updating TWS for TWS automation; use the upstream guidance for Gateway. Match the installed TWS/Gateway build and configure paths in the supplied launcher; do not copy an old build number from a tutorial.

The launcher names documented upstream are `StartTWS.bat` / `StartGateway.bat` on Windows, `twsstart.sh` / `gatewaystart.sh` on Linux, and `twsstartmacos.sh` / `gatewaystartmacos.sh` on macOS. Inspect the matching release's script and set its paths/version/configuration **before** invoking it. Its settings-directory option must point to a new isolated Paper profile. This guide does not supply a scheduled task, daemon, auto-restart loop or unattended login script. Do not start IBC while another TWS/Gateway session may be affected.

The [credential-free teaching template](../examples/setup/ibc-paper-readonly.ini.example) records a conservative Paper configuration. It is a partial example, not a drop-in replacement for every upstream release. Copy/merge it into a private local configuration outside the repository, using the matching upstream key definitions. Empty login fields leave authentication to you. Keep normal two-factor authentication; never put a password on a command line, in a notebook or in Git.

The key distinctions are `TradingMode=paper` (session choice), `ReadOnlyApi=yes` (API order restriction) and `ReadOnlyLogin` (a different login mode). The template keeps the IBC command server off and does not override the API port. It does not take over an existing session. After startup, verify the Paper UI, actual port and Read-Only checkbox again; text in a template does not prove the resulting runtime configuration. See the [upstream configuration reference](https://github.com/IbcAlpha/IBC/blob/master/resources/config.ini).

IBC is GPL-3.0 licensed upstream. We link to it and supply our own short example; we do not vendor its source, binaries or full configuration. Its license remains separate from this companion's MIT license.

## 5. Troubleshooting and completion

- Connection refused: check the application is open, Paper login is complete and the notebook matches its actual port.
- Client ID in use: stop this attempt; select a genuinely spare ID yourself. Do not disconnect the existing client or use ID 0.
- Authentication/session conflict: return to the UI. Do not suppress 2FA or override another login.
- Quotes/Greeks missing: retain the incomplete report and numeric error codes; check entitlements and market hours. Never substitute a model price for an independent quote or relabel delayed fields live.
- Finished or interrupted: the helper cancels its own quote subscriptions and disconnects its client. Verify no notebook task remains running before reconnecting. It does not close TWS, Gateway, IBC or any other API client.

**Validation boundary:** notebook defaults, read-only request guards and simulated callbacks are tested offline. Installation/IBC startup and a fresh broker-connected session are not certified by those tests. No order is part of setup verification. Clear outputs before sharing and keep credentials, local configuration, logs and broker data private.

[Book website](https://0dteoption.com/) · [Reader resources](https://0dteoption.com/resources/)
