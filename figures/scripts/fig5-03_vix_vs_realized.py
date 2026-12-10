"""Fig 5-03 (2026 edition, new): VIX vs subsequently realised 21-day S&P 500 vol, monthly means."""
from common import *
m = spx_vol_panel().dropna(subset=["vix", "rv21_fwd"])
mm = m[["vix", "rv21_fwd"]].resample("ME").mean()
fig, ax = new()
ax.plot(mm.index, mm.vix, color=INK, label="VIX (implied, 30-day)")
ax.plot(mm.index, mm.rv21_fwd, color=D2, lw=0.8, label="Realized vol, next 21 trading days")
ax.set_ylabel("Annualized volatility (%)"); ax.legend(loc="upper left")
ax.set_title("S&P 500: implied vs subsequently realized vol (monthly)")
record("fig5-03", mean_vix=m.vix.mean(), mean_rv=m.rv21_fwd.mean(), end=m.index[-1])
save(fig, "fig5-03_vix_vs_realized", src("^GSPC", "VIX", extra=f"{m.index[0]:%Y-%m} to {m.index[-1]:%Y-%m} (last date with 21 days of forward data)."))
