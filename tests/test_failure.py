# -*- coding: utf-8 -*-
from __future__ import annotations

import asyncio
import copy
import pickle
import subprocess

import pytest

from typed_failure import 失敗, 失敗か, 添え書き, 種類を決める


def _作る(e):
    try:
        raise e
    except BaseException:
        return 失敗(f"落ちた: {e}")


def test_strとして変わらない():
    v = _作る(ValueError("x"))
    assert isinstance(v, str) and v == "落ちた: x"
    assert v + "!" == "落ちた: x!" and v[:3] == "落ちた"
    assert 失敗か(v) and not 失敗か(v + "!")   # 加工すると素の str に戻る


@pytest.mark.parametrize("e,種類", [
    (ValueError("x"), "入力"), (KeyError("k"), "入力"),
    (ImportError("no module"), "環境"),
    (TimeoutError(), "時間切れ"), (asyncio.TimeoutError(), "時間切れ"),
    (subprocess.TimeoutExpired("c", 1), "時間切れ"),
    (ConnectionError(), "外部"), (PermissionError(), "外部"),
    (RuntimeError("?"), "内部"),
])
def test_種類はexceptの中で拾われる(e, 種類):
    v = _作る(e)
    assert v.種類 == 種類 and v.例外型 == type(e).__name__


def test_型名だけで外部と時間切れを分ける():
    class HTTPStatusError(Exception): ...
    class ReadTimeout(Exception): ...
    assert 種類を決める(HTTPStatusError()) == "外部"
    assert 種類を決める(ReadTimeout()) == "時間切れ"
    assert 種類を決める(Exception("page.goto: net::ERR_NAME_NOT_RESOLVED")) == "外部"


def test_知らない種類は内部に倒す():
    assert 失敗("x", 種類="何か").種類 == "内部"


def test_pickleとcopyで種類が残る():
    v = 失敗("x", 種類="環境")
    for w in (pickle.loads(pickle.dumps(v)), copy.deepcopy(v)):
        assert isinstance(w, 失敗) and w.種類 == "環境" and w == "x"


def test_添え書きは種類ごと():
    assert "実行されなかったとは限らない" in 添え書き(失敗("t", 種類="時間切れ"))
    assert "どこまで効いたかは分からない" in 添え書き(失敗("t", 種類="中断"))
    assert 添え書き("ふつうの返り") == ""


def test_reprで型が見える():
    assert repr(失敗("x", 種類="外部")) == "失敗[外部]('x')"
