from nostr_sdk import Client, RelayUrl, Filter, Events, Kind, KindStandard, PublicKey
from datetime import timedelta
import asyncio
import json

RELAY = "wss://yabu.me"

async def get_profiles(client: Client, pubkeys: list[PublicKey]) -> dict[str, dict]:
    """
    pubkeyのリストからプロフィール（kind 0）を取得し、
    pubkey(hex) -> {"display_name": str, "is_bot": bool} のマッピングを返す
    """
    if not pubkeys:
        return {}

    profile_filter: Filter = (
        Filter().kind(Kind.from_std(KindStandard.METADATA)).authors(pubkeys)
    )
    profile_events: Events = await client.fetch_events(
        profile_filter, timedelta(seconds=10)
    )

    profiles = {}
    for profile_event in profile_events.to_vec():
        try:
            content = json.loads(profile_event.content())
            display_name = content.get("display_name") or content.get("name") or ""
            is_bot = content.get("bot", False)
            profiles[profile_event.author().to_hex()] = {
                "display_name": display_name,
                "is_bot": is_bot,
            }
        except json.JSONDecodeError:
            pass

    return profiles


# 除外するnpubリスト
EXCLUDED_NPUBS: list[str] = [
    "npub1y6qr0pl5l9g6djm69su4gevpg2kwu8d69cc5ehnhl8pzea2nl53qhdmp7f",
    "npub150qnaaxfan8auqdajvn292cgk2khm3tl8dmakamj878z44a6yntqk7uktv",
    "npub1kry27g267aj6zfxzp3hr0dypmu9kchjqd7t8c0gyy94mrpp3wjnqqg40t5",
    "npub13z3xmpdc0366wnt9valywxxyzmq3373rzgsk7gam02mem74jy95q6ghnlq",
    "npub16u6jx85wavk5n0kw5r46ma7dunupsp7acmtn3xys7keqvlsfjxpsar5q5c",
    "npub1kamad0sd3gq8lqzdzpsht7yv7tetarwznvjceeymhecagwtr93tsq7yzx6",
    "npub1ca8npjwghjuv2j7jq0mkngmcyz0evldrtu8uxefyc0cyektye7mqvnhxqh",
    "npub1c3k3a6nf4u2nme0jsgdvj4t9dqzgdr8aj0nglr88q9nltdtqh49sehml6g"
]


async def get_events(kinds: int, limit=100)->list[tuple[str,str]]:
    client = Client()
    relay_url = RelayUrl.parse(RELAY)
    await client.add_relay(relay_url)
    await client.connect()

    # 除外するpubkeyをhex形式に変換
    excluded_hex_pubkeys: set[str] = set()
    for npub in EXCLUDED_NPUBS:
        try:
            pubkey = PublicKey.parse(npub)
            excluded_hex_pubkeys.add(pubkey.to_hex())
        except Exception:
            print("無効なnpub", npub)
            pass  # 無効なnpubは無視

    # テキストノートを取, npub得
    filter: Filter = Filter().kind(Kind.from_std(KindStandard.TEXT_NOTE)).limit(limit)
    events: Events = await client.fetch_events(filter, timedelta(seconds=10))

    # Eventsオブジェクトは一度しか消費できないのでリストに変換
    event_list = events.to_vec()

    # イベントの作者のpubkeyを収集
    pubkeys = list(set(event.author() for event in event_list))

    # プロフィールを取得
    profiles = await get_profiles(client, pubkeys)

    # [[display_name, content], ...] の形式で結果を作成（Botと除外リストを除外）
    result = []
    for event in event_list:
        author_hex = event.author().to_hex()
        # 除外リストに含まれている場合はスキップ
        if author_hex in excluded_hex_pubkeys:
            continue
        profile = profiles.get(author_hex, {})
        # Botフラグがついている場合はスキップ
        if profile.get("is_bot", False) and "RSS" in str(profile.get("display_name")):
            continue
        display_name = profile.get("display_name", "")
        result.append((display_name, event.content()))

    return result
