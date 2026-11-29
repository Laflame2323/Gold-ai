import pytest

import research_training_job as training
from market_storage import MarketStorageError


def test_training_rejects_non_gold_symbol(monkeypatch):
    monkeypatch.setattr(
        training,
        "get_latest_mt5_source",
        lambda: {"symbol": "EURUSD", "source": "MT5:Exness-MT5Trial9"},
    )
    saved = []
    monkeypatch.setattr(training, "_save_run", lambda row: saved.append(row))

    with pytest.raises(MarketStorageError, match="restricted to XAUUSDm"):
        training.run_training()

    assert saved == []


def test_training_rejects_timeframe_from_different_source(monkeypatch):
    source = "MT5:Exness-MT5Trial9"
    monkeypatch.setattr(
        training,
        "get_latest_mt5_source",
        lambda: {"symbol": "XAUUSDm", "source": source},
    )
    monkeypatch.setattr(
        training,
        "get_mt5_market_candles",
        lambda symbol, provider, timeframe, max_candles: {
            "symbol": symbol,
            "provider_source": "MT5:DifferentBroker",
            "count": 1200,
            "last_candle_at": "2026-11-29T08:00:00+00:00",
            "age_seconds": 60,
            "data_status": "recent",
            "candles": [],
        },
    )
    saved = []
    monkeypatch.setattr(training, "_save_run", lambda row: saved.append(row))

    with pytest.raises(MarketStorageError, match="do not match"):
        training.run_training()

    assert saved == []
