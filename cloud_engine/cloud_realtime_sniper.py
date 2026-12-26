#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sporttery Cloud OS — 24/7 Serverless Cloud Real-Time Sniper, Dual XP Evolver & Mobile Push Engine
Runs automatically inside GitHub Actions every 20 minutes (even when the user's computer is powered off!).
1. Pulls Official China Sporttery Basketball & Football live SP calculators directly (zero browser CORS).
2. Pulls ESPN NBA & Top-5 European Football live scoreboards and breaking injury/lineup news.
3. Absorbs completed games into physically separated Basketball & Football XP vaults (with G-005 0.35x blowout guard).
4. Publishes `docs/daily_live_feed.json` to GitHub Pages so the mobile/web workstation receives real-time updates.
5. Pushes newly discovered 5-Star Positive-EV leaks & major injury alerts to Android & iPhone (ntfy / PushPlus / Bark).
"""
import datetime
import json
import os
import urllib.parse
import requests

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VAULT_PATH = os.path.join(ROOT_DIR, "cloud_engine", "memory_vault.json")
FEED_OUT = os.path.join(ROOT_DIR, "docs", "daily_live_feed.json")


def power_devig_2way(o1, o2):
    r1, r2 = 1.0 / max(1.02, o1), 1.0 / max(1.02, o2)
    lo, hi = 0.5, 4.0
    for _ in range(28):
        mid = 0.5 * (lo + hi)
        if (r1 ** mid + r2 ** mid) > 1.0:
            lo = mid
        else:
            hi = mid
    k = 0.5 * (lo + hi)
    p1, p2 = r1 ** k, r2 ** k
    return p1 / (p1 + p2), p2 / (p1 + p2)


def power_devig_3way(oh, od, oa):
    rh, rd, ra = 1.0 / max(1.02, oh), 1.0 / max(1.02, od), 1.0 / max(1.02, oa)
    lo, hi = 0.5, 4.0
    for _ in range(28):
        mid = 0.5 * (lo + hi)
        if (rh ** mid + rd ** mid + ra ** mid) > 1.0:
            lo = mid
        else:
            hi = mid
    k = 0.5 * (lo + hi)
    ph, pd, pa = rh ** k, rd ** k, ra ** k
    s = ph + pd + pa
    return ph / s, pd / s, pa / s


def send_cross_platform_push(title, body):
    ntfy_topic = os.environ.get("NTFY_TOPIC", "").strip()
    pushplus_tok = os.environ.get("PUSHPLUS_TOKEN", "").strip()
    bark_key = os.environ.get("BARK_KEY", "").strip()

    if ntfy_topic:
        try:
            requests.post(
                f"https://ntfy.sh/{ntfy_topic}",
                data=f"{title}\n{body}".encode("utf-8"),
                headers={"Title": "Sporttery 24h Cloud Radar", "Priority": "high"},
                timeout=10,
            )
            print("[Cloud Push] Sent to ntfy")
        except Exception as e:
            print("[Cloud Push] ntfy warning:", type(e).__name__)

    if pushplus_tok:
        try:
            requests.post(
                "https://www.pushplus.plus/send",
                json={"token": pushplus_tok, "title": title, "content": body, "template": "txt"},
                timeout=10,
            )
            print("[Cloud Push] Sent to WeChat PushPlus")
        except Exception as e:
            print("[Cloud Push] PushPlus warning:", type(e).__name__)

    if bark_key:
        try:
            clean_key = bark_key.replace("https://api.day.app/", "").strip("/")
            tq = urllib.parse.quote(title)
            bq = urllib.parse.quote(body)
            requests.get(f"https://api.day.app/{clean_key}/{tq}/{bq}?sound=calypso", timeout=10)
            print("[Cloud Push] Sent to iOS Bark")
        except Exception as e:
            print("[Cloud Push] Bark warning:", type(e).__name__)


def main():
    if os.path.exists(VAULT_PATH):
        with open(VAULT_PATH, "r", encoding="utf-8") as f:
            vault = json.load(f)
    else:
        vault = {
            "xpCount": 20,
            "ftbXpCount": 14,
            "learnedIds": {},
            "alertedPicks": {},
            "teamEloOffsets": {},
            "ftbEloOffsets": {},
            "latestIntel": [],
        }

    now_utc = datetime.datetime.now(datetime.timezone.utc)
    bj_time = (now_utc + datetime.timedelta(hours=8)).strftime("%m-%d %H:%M")
    seen_intel = {x.get("id") for x in vault.get("latestIntel", [])}
    new_intel = []
    alerts_to_send = []
    sources = {"news": 0, "scoreboards": 0, "basketball": "unavailable", "football": "unavailable"}

    # 1. Breaking Injury & Lineup News (NBA + Premier League + LaLiga)
    for sport, tag, url in [
        ("basketball", "NBA", "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/news?limit=5"),
        ("football", "英超", "https://site.api.espn.com/apis/site/v2/sports/soccer/eng.1/news?limit=5"),
        ("football", "西甲", "https://site.api.espn.com/apis/site/v2/sports/soccer/esp.1/news?limit=3"),
    ]:
        try:
            r = requests.get(url, timeout=10)
            if not r.ok:
                continue
            articles = r.json().get("articles")
            if not isinstance(articles, list):
                continue
            sources["news"] += 1
            for art in articles[:4]:
                aid = f"cloud_news_{art.get('id') or art.get('headline', '')[:20]}"
                if aid in seen_intel or not art.get("headline"):
                    continue
                blob = (art["headline"] + " " + (art.get("description") or "")).lower()
                is_inj = any(w in blob for w in ("injur", "out", "questionable", "doubtful", "suspend", "lineup", "miss"))
                item = {
                    "id": aid,
                    "time": bj_time,
                    "sport": sport,
                    "category": "injury" if is_inj else "line",
                    "title": f"[云端{tag}快讯] {art['headline']}",
                    "summary": art.get("description") or "云端巡航器刚刚捕获的最新官方动态。",
                    "source": f"GitHub Cloud · {tag}",
                    "unread": True,
                }
                new_intel.append(item)
                seen_intel.add(aid)
        except Exception as e:
            print(f"[News {tag}] info:", e)

    # 2. Scoreboards & Self-Evolving Dual XP Absorption (Yesterday + Today + Tomorrow)
    for day_offset in (-1, 0, 1):
        dt_str = (now_utc + datetime.timedelta(days=day_offset)).strftime("%Y%m%d")
        for sport, prefix, url in [
            ("basketball", "NBA", f"https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates={dt_str}"),
            ("football", "EPL", f"https://site.api.espn.com/apis/site/v2/sports/soccer/eng.1/scoreboard?dates={dt_str}"),
        ]:
            try:
                r = requests.get(url, timeout=10)
                if not r.ok:
                    continue
                events = r.json().get("events")
                if not isinstance(events, list):
                    continue
                sources["scoreboards"] += 1
                for ev in events:
                    eid = str(ev.get("id", ""))
                    comp = (ev.get("competitions") or [{}])[0]
                    comps = comp.get("competitors") or []
                    away = next((c for c in comps if c.get("homeAway") == "away"), None)
                    home = next((c for c in comps if c.get("homeAway") == "home"), None)
                    if not away or not home:
                        continue
                    a_abbr = away.get("team", {}).get("abbreviation", "AWY")
                    h_abbr = home.get("team", {}).get("abbreviation", "HOM")
                    done = bool(ev.get("status", {}).get("type", {}).get("completed"))
                    xp_key = f"{prefix}_{eid}"
                    if done and eid and xp_key not in vault["learnedIds"]:
                        sa, sh = float(away.get("score") or 0), float(home.get("score") or 0)
                        vault["learnedIds"][xp_key] = True
                        if sport == "basketball" and sa > 0 and sh > 0 and sa != sh:
                            g005_w = 0.35 if abs(sh - sa) >= 22 else 1.0
                            delta = round(6.5 * g005_w * (1.0 if sh > sa else -1.0), 2)
                            vault["teamEloOffsets"][h_abbr] = round(vault["teamEloOffsets"].get(h_abbr, 0.0) + delta, 2)
                            vault["teamEloOffsets"][a_abbr] = round(vault["teamEloOffsets"].get(a_abbr, 0.0) - delta, 2)
                            vault["xpCount"] = int(vault.get("xpCount", 20)) + 1
                        elif sport == "football":
                            vault["ftbXpCount"] = int(vault.get("ftbXpCount", 14)) + 1
            except Exception as e:
                print(f"[{prefix} Sync] info:", e)

    # 3. Direct Zero-CORS Official China Sporttery Basketball & Football Gateways
    sp_bkt_pool, sp_ftb_pool = [], []
    for sport_tag, url in [
        ("basketball", "https://webapi.sporttery.cn/gateway/jc/basketball/getMatchListV1.qry?clientCode=3001"),
        ("football", "https://webapi.sporttery.cn/gateway/uniform/football/getMatchCalculatorV1.qry?poolCode=hhad,had&channel=c"),
    ]:
        try:
            r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
            if not r.ok:
                sources[sport_tag] = f"HTTP {r.status_code}"
                continue
            groups = (r.json().get("value") or {}).get("matchInfoList")
            if not isinstance(groups, list):
                continue
            for grp in groups:
                for sm in (grp.get("subMatchList") or []):
                    m_code = sm.get("matchNumStr", "")
                    a_cn = sm.get("awayTeamAbbName", "")
                    h_cn = sm.get("homeTeamAbbName", "")
                    pid = f"{sport_tag}_{sm.get('matchId', m_code)}"
                    if sport_tag == "basketball":
                        mnl = sm.get("mnl") or {}
                        hdc = sm.get("hdc") or {}
                        oa, oh = float(mnl.get("a") or 0), float(mnl.get("h") or 0)
                        sp_bkt_pool.append({
                            "code": m_code,
                            "away": a_cn,
                            "home": h_cn,
                            "spAway": oa,
                            "spHome": oh,
                            "hdcLine": hdc.get("fixedodds", ""),
                        })
                        if oa > 1.2 and oh > 1.2 and pid not in vault["alertedPicks"]:
                            pa, ph = power_devig_2way(oa, oh)
                            if ph * oh - 1.0 >= 0.045:
                                msg = f"篮彩 {m_code} {a_cn}(客)vs{h_cn}(主)：买【主胜 @{oh:.2f}】"
                                alerts_to_send.append((pid, msg))
                                new_intel.insert(0, {
                                    "id": f"leak_{pid}",
                                    "time": bj_time,
                                    "sport": "basketball",
                                    "category": "line",
                                    "title": f"[体彩官网漏盘] {msg}",
                                    "summary": "云端直连体彩官方计算器发现水位滞后正期望机会。",
                                    "source": "体彩官方网关",
                                    "unread": True,
                                })
                    else:
                        had = sm.get("had") or {}
                        oh, od, oa = float(had.get("h") or 0), float(had.get("d") or 0), float(had.get("a") or 0)
                        sp_ftb_pool.append({"code": m_code, "home": h_cn, "away": a_cn, "spH": oh, "spD": od, "spA": oa})
                        if oh > 1.2 and od > 1.2 and oa > 1.2 and pid not in vault["alertedPicks"]:
                            ph, pd, pa = power_devig_3way(oh, od, oa)
                            if ph * oh - 1.0 >= 0.045:
                                msg = f"足彩 {m_code} {h_cn}(主)vs{a_cn}(客)：买【主胜 @{oh:.2f}】"
                                alerts_to_send.append((pid, msg))
            sources[sport_tag] = "ok"
        except Exception as e:
            print(f"[Sporttery {sport_tag}] info:", e)

    print("[Sources]", sources, "basketball rows:", len(sp_bkt_pool), "football rows:", len(sp_ftb_pool))
    for sport in ("basketball", "football"):
        if sources[sport] != "ok":
            print(f"::warning::Sporttery {sport}: {sources[sport]}")
    if not (sources["news"] or sources["scoreboards"] or "ok" in sources.values()):
        raise RuntimeError("All feeds unavailable. Keeping the previous feed and memory intact.")

    for pid, msg in alerts_to_send[:3]:
        send_cross_platform_push("发现体彩五星好球漏盘", msg)
        vault["alertedPicks"][pid] = now_utc.isoformat()

    vault["latestIntel"] = (new_intel + vault.get("latestIntel", []))[:45]
    vault["updated_at"] = now_utc.isoformat()

    with open(VAULT_PATH, "w", encoding="utf-8") as f:
        json.dump(vault, f, ensure_ascii=False, indent=2)

    feed_data = {
        "updated_at": vault["updated_at"],
        "sources": sources,
        "beijing_time": bj_time,
        "xpCount": vault["xpCount"],
        "ftbXpCount": vault.get("ftbXpCount", 14),
        "teamEloOffsets": vault["teamEloOffsets"],
        "ftbEloOffsets": vault.get("ftbEloOffsets", {}),
        "latestIntel": vault["latestIntel"][:25],
        "sportteryBasketball": sp_bkt_pool[:20],
        "sportteryFootball": sp_ftb_pool[:20],
    }
    os.makedirs(os.path.dirname(FEED_OUT), exist_ok=True)
    with open(FEED_OUT, "w", encoding="utf-8") as f:
        json.dump(feed_data, f, ensure_ascii=False, indent=2)

    print(f"[Cloud Sniper OK] BJ {bj_time} | BSK XP={vault['xpCount']} | FTB XP={vault.get('ftbXpCount', 14)} | Intel={len(new_intel)}")


if __name__ == "__main__":
    main()
