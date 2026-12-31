"""可嵌入任意创易云软件原型的一次性序列号核销守卫 SDK（单文件、仅依赖标准库）。"""
import hashlib
import hmac
import json
import os
import platform
import socket
import subprocess
import urllib.error
import urllib.request
from functools import lru_cache
from pathlib import Path
from typing import Optional

FINGERPRINT_VERSION = 2

# 以下验签常量与逻辑与 app/core.py 保持同步（SDK 自包含，不依赖本仓库其他模块）
PLACEHOLDER_SECRET = "cyy-master-hmac-secret-change-in-prod"
SIG_LENGTH_LEGACY = 8
SIG_LENGTH_MAX = 16
DEFAULT_SECRET = os.environ.get("CYY_LICENSE_SECRET", PLACEHOLDER_SECRET)


def _sign(product_code: str, tier: str, nonce: str, secret: str = DEFAULT_SECRET) -> str:
    msg = f"{product_code.upper()}|{tier.upper()}|{nonce.upper()}".encode("utf-8")
    return hmac.new(secret.encode("utf-8"), msg, hashlib.sha256).hexdigest().upper()[:SIG_LENGTH_MAX]


def verify_signature(serial_key: str, expected_product: Optional[str] = None, secret: str = DEFAULT_SECRET) -> tuple[bool, str, dict]:
    """单文件内联验签：兼容 8 位（旧）与 16 位（新）签名。"""
    parts = serial_key.strip().upper().split("-")
    if len(parts) != 5 or parts[0] != "CYY":
        return False, "序列号格式无效", {}
    _, prod, tier, nonce, sig = parts
    if expected_product:
        norm_exp = expected_product.upper().replace("-", "")[:6]
        if prod != norm_exp:
            return False, f"序列号产品不匹配（期望 {norm_exp}，实际 {prod}）", {}
    if len(sig) not in (SIG_LENGTH_LEGACY, SIG_LENGTH_MAX) or not sig.isascii():
        return False, "序列号签名校验失败", {}
    expected_sig = _sign(prod, tier, nonce, secret=secret)
    if not hmac.compare_digest(sig, expected_sig[: len(sig)]):
        return False, "序列号签名校验失败", {}
    return True, "签名有效", {"product": prod, "tier": tier, "nonce": nonce}


@lru_cache(maxsize=1)
def _read_machine_id() -> str:
    """读取操作系统级机器唯一标识；取不到时返回空串（指纹降级为主机名+路径）。"""
    try:
        machine_id = Path("/etc/machine-id").read_text(encoding="utf-8").strip()
        if machine_id:
            return machine_id
    except OSError:
        pass
    try:
        out = subprocess.run(
            ["ioreg", "-rd1", "-c", "IOPlatformExpertDevice"],
            capture_output=True, text=True, timeout=5,
        ).stdout
        for line in out.splitlines():
            if "IOPlatformUUID" in line:
                value = line.split("=", 1)[-1].strip().strip('"')
                if value:
                    return value
    except (OSError, subprocess.SubprocessError):
        pass
    try:
        import winreg  # type: ignore[import-not-found]

        with winreg.OpenKey(  # type: ignore[attr-defined]
            winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Cryptography",  # type: ignore[attr-defined]
        ) as key:
            value, _ = winreg.QueryValueEx(key, "MachineGuid")  # type: ignore[attr-defined]
            if value:
                return str(value)
    except (ImportError, OSError):
        pass
    return ""


def _legacy_instance_fingerprint(app_dir: Path) -> str:
    """v1 指纹（主机名×2 + 路径），仅用于兼容升级前写入的激活锁文件。"""
    raw = f"{socket.gethostname()}|{platform.node()}|{app_dir.resolve()}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


def get_instance_fingerprint(app_dir: Path) -> str:
    """v2 指纹：加入机器唯一标识，降低同主机名异机绕过风险。"""
    machine_id = _read_machine_id()
    raw = f"{machine_id or socket.gethostname()}|{socket.gethostname()}|{platform.node()}|{app_dir.resolve()}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


def _lock_fingerprint_matches(saved: dict, app_dir: Path, fingerprint: str) -> bool:
    saved_fp = saved.get("instance_fingerprint")
    if saved_fp == fingerprint:
        return True
    # 兼容升级前写入的 v1 指纹锁文件
    return saved_fp == _legacy_instance_fingerprint(app_dir)


def ensure_activated(product_code: str, app_dir: Path, serial_key: Optional[str] = None) -> dict:
    """校验当前部署实例是否已激活；首次激活时向核销服务发起一次性核销并写入本地锁。"""
    lock_file = app_dir / ".chuangyiyun_activated.lock"
    fp = get_instance_fingerprint(app_dir)

    if lock_file.exists():
        saved = json.loads(lock_file.read_text(encoding="utf-8"))
        if _lock_fingerprint_matches(saved, app_dir, fp) and saved.get("product_code") == product_code.upper():
            if saved.get("instance_fingerprint") != fp:
                # 旧 v1 指纹锁就地升级为 v2，避免已激活客户升级后被误判
                saved["instance_fingerprint"] = fp
                saved["fingerprint_version"] = FINGERPRINT_VERSION
                lock_file.write_text(json.dumps(saved, ensure_ascii=False, indent=2), encoding="utf-8")
            return {"ok": True, "mode": "already_activated", **saved}
        raise RuntimeError("检测到非本机/非本目录复制的激活锁，请重新使用新的一次性序列号激活")

    key = (serial_key or os.environ.get("CYY_SERIAL_KEY", "")).strip()
    if not key:
        raise RuntimeError("缺少一次性序列号（请设置环境变量 CYY_SERIAL_KEY 或在激活页输入）")

    server_url = os.environ.get("CYY_LICENSE_SERVER", "").strip()
    if server_url:
        req = urllib.request.Request(
            f"{server_url.rstrip('/')}/api/keys/verify",
            data=json.dumps({
                "serial_key": key,
                "product_code": product_code,
                "instance_fingerprint": fp,
            }).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                record = data["activation"]
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", errors="ignore")
            raise RuntimeError(f"序列号核销被拒绝: {detail}") from e
    else:
        ok, msg, meta = verify_signature(key, expected_product=product_code)
        if not ok:
            raise RuntimeError(msg)
        # 离线防重放记录（同一宿主机记录已用过的序列号）
        used_log = Path.home() / ".cyy_used_serials.json"
        used = json.loads(used_log.read_text(encoding="utf-8")) if used_log.exists() else {}
        if key.upper() in used:
            raise RuntimeError("该序列号已在本地使用过一次，禁止重复部署")
        used[key.upper()] = {"product_code": product_code.upper(), "instance_fingerprint": fp}
        used_log.write_text(json.dumps(used, ensure_ascii=False, indent=2), encoding="utf-8")
        record = {"serial_key": key.upper(), "product_code": product_code.upper(), "tier": meta["tier"], "instance_fingerprint": fp}

    record["fingerprint_version"] = FINGERPRINT_VERSION
    lock_file.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"ok": True, "mode": "newly_activated", **record}


def revalidate(app_dir: Path, strict: bool = False) -> dict:
    """凭本地锁文件中的核销回执向服务端复核激活状态（远程停用 / 补发替换检测）。

    返回 {"ok": bool, "status": "valid"|"invalid"|"unreachable"|"offline"|"no_receipt"|"not_activated", "message": str}。
    strict=True 时服务端拒绝会抛 RuntimeError；网络不可达默认降级返回 ok=False。
    """
    lock_file = app_dir / ".chuangyiyun_activated.lock"
    if not lock_file.exists():
        return {"ok": False, "status": "not_activated", "message": "未找到本地激活锁"}
    saved = json.loads(lock_file.read_text(encoding="utf-8"))
    server_url = os.environ.get("CYY_LICENSE_SERVER", "").strip()
    if not server_url:
        return {"ok": False, "status": "offline", "message": "未配置 CYY_LICENSE_SERVER，无法远程复核"}
    receipt = saved.get("receipt", "")
    if not receipt:
        return {"ok": False, "status": "no_receipt", "message": "本地锁文件缺少核销回执（离线激活不支持远程复核）"}
    req = urllib.request.Request(
        f"{server_url.rstrip('/')}/api/keys/revalidate",
        data=json.dumps({
            "serial_key": saved.get("serial_key", ""),
            "instance_fingerprint": get_instance_fingerprint(app_dir),
            "receipt": receipt,
        }).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return {"ok": True, "status": "valid", "message": data.get("message", ""), "activation": data.get("status", {})}
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", errors="ignore")
        message = f"远程复核被拒绝: {detail}"
        if strict:
            raise RuntimeError(message) from e
        return {"ok": False, "status": "invalid", "message": message}
    except (urllib.error.URLError, OSError, ValueError) as e:
        message = f"远程复核暂不可用: {e}"
        if strict:
            raise RuntimeError(message) from e
        return {"ok": False, "status": "unreachable", "message": message}
