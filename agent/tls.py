"""Build a CA bundle (certifi + Windows trust store) so internal CAs verify properly."""
from __future__ import annotations

import ssl
from pathlib import Path


def ca_bundle(dest: Path) -> str:
    """Write a PEM bundle to `dest` (reused if present) and return its path."""
    if dest.exists() and dest.stat().st_size > 0:
        return str(dest)
    parts: list[str] = []
    try:
        import certifi  # noqa: PLC0415
        parts.append(Path(certifi.where()).read_text(encoding="ascii", errors="ignore"))
    except ImportError:
        pass
    if hasattr(ssl, "enum_certificates"):  # Windows only
        for store in ("ROOT", "CA"):
            try:
                for cert, enc, _trust in ssl.enum_certificates(store):
                    if enc == "x509_asn":
                        parts.append(ssl.DER_cert_to_PEM_cert(cert))
            except OSError:
                continue
    if not parts:
        raise RuntimeError("no CA certificates found (install certifi)")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text("\n".join(parts), encoding="ascii", errors="ignore")
    return str(dest)
