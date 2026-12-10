# Third-party software and content

The project code retains its existing MIT license and copyright notice in LICENSE. That license does not cover the book, its cover, or third-party dependencies.

The offline order-object lesson imports ib_async (BSD-2-Clause). It is installed separately through Python packaging, not copied into this ZIP. Its copyright holders and full license are supplied in the installed distribution; primary source: https://github.com/ib-api-reloaded/ib_async/blob/main/LICENSE . Retain its notices if redistributing that dependency.

Matplotlib is used to generate the included original synthetic plots and is an optional installed dependency. It uses the Matplotlib license and includes third-party components with their own notices: https://matplotlib.org/stable/project/license.html . pytest and JupyterLab are development/notebook dependencies installed separately under their own licenses. This ZIP does not vendor their source or binaries.

The optional research archive (docs/RESEARCH_ARCHIVE.md) uses pandas (BSD-3-Clause), SciPy (BSD-3-Clause) and yfinance (Apache-2.0), installed separately. yfinance downloads Yahoo Finance data, which is subject to Yahoo's terms (personal use); Cboe index history is downloaded from Cboe's public CSV files. The committed CSV files in figures/data/public/ hold only published figures, event lists with source URLs, and correlations; the book text is not included, and the notebooks carry short chapter notes and figure captions.

The sample JSON/CSV files contain invented inputs. No licensed broker quote export, real account information, book text, proprietary dataset or third-party photograph is included. Linked vendor documentation and trademarks remain the property of their owners; these examples imply no affiliation or endorsement.


IBC is an optional external GPL-3.0 project, not an IBKR product. Only upstream links and an independently written short credential-free setup example are included; no IBC source, binaries or complete upstream configuration are vendored. Its original upstream was retired and archived September 1, 2026. See docs/TWS_GATEWAY_IBC_SETUP.md for the checked sources and compatibility limits.
