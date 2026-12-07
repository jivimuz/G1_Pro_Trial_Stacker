# Repositori: jivimuz/G1_Pro_Trial_Stacker
# -*- coding: utf-8 -*-
"""Contoh skrip integrasi Claude Code / Anthropic SDK untuk asisten otomatisasi Rencana A."""

import os
import sys

def main():
    print("=== G1 Pro Trial Stacker - Integrasi Claude Code / Anthropic SDK ===")
    api_key = os.environ.get("ANTHROPIC_API_KEY", "")
    if not api_key:
        print("[!] ANTHROPIC_API_KEY tidak ditemukan di environment variable.")
        print("    Silakan set dengan: export ANTHROPIC_API_KEY='your-api-key'")
        return

    try:
        import anthropic
        client = anthropic.Anthropic(api_key=api_key)
        response = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=1024,
            messages=[
                {"role": "user", "content": "Halo Claude, jelaskan bagaimana cara kerja penumpukan uji coba Google AI Pro (G1 Pro Trial Stacker)."}
            ]
        )
        print("\nRespons dari Claude:")
        print(response.content[0].text)
    except ImportError:
        print("[X] Pustaka 'anthropic' belum terpasang. Jalankan: pip install anthropic")
    except Exception as e:
        print(f"[X] Terjadi kesalahan saat memanggil Claude API: {e}")

if __name__ == "__main__":
    main()
