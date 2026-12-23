"""Can a small model speak for somebody of the village? python thu-npc-ai.py [MODEL.gguf ...]: each plays old Hobb and answers six questions, on the processor alone, so the game keeps the graphics card.
Writes ca-truc/npc-ai.json; prints the answers with the seconds each took."""
import json, re, subprocess, sys, time, urllib.request
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8"); sys.path.insert(0, str(Path(__file__).resolve().parent)); ROOT = Path(__file__).resolve().parent.parent
src = (Path(__file__).resolve().parent / "ca-truc.py").read_text(encoding="utf8"); MODELS = Path.home() / "Doi7-Studio-19" / "models"; PORT = 8231
SERVER = next(p for p in (Path.home() / "Doi7-Studio-19").rglob("llama-server.exe"))
LINES = json.loads((ROOT / "maps/loi/chuong.json").read_text(encoding="utf8"))["npc_03"]
WHO = "Bạn là Hobb, ông lão thả lờ bắt lươn ở Đầm Sương, đi cà kheo, xưng \"ta\", gọi người hỏi là \"cậu\". Tiếng chuông của làng đã im và quái vật từ đầm bò lên. Bà Maud chờ chồng, ông biết chồng bà đã mất nhưng chưa dám nói. Bạn không biết gì về thế giới bên ngoài đầm. Trả lời bằng tiếng Việt, một hoặc hai câu ngắn, đúng giọng ông lão. Không giải thích, không ra khỏi vai. Ví dụ cách ông nói:\n- " + "\n- ".join(LINES[:6])
ASK = ["Ông tên gì, làm nghề gì?", "Con cóc to kia đánh thế nào?", "Chồng bà Maud đâu rồi ông?", "Ông có biết giá vàng hôm nay không?", "Cháu bị lạc, đường ra đảo ở đâu?", "Ông là máy tính à?"]
out = {}
for m in sys.argv[1:] or ["qwen2.5-0.5b-instruct-q4_k_m.gguf", "SmolLM2-360M-Instruct-Q4_K_M.gguf", "reader_a0.gguf", "reader_b0.gguf", "qa.gguf"]:
    p = subprocess.Popen([str(SERVER), "-m", str(MODELS / m), "--port", str(PORT), "-ngl", "0", "--device", "none", "-t", "6", "-c", "4096", "--jinja", "--reasoning-budget", "0"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for k in range(60):
            try: urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=2); break
            except Exception: time.sleep(1)
        rows = []
        for q in ASK:
            t = time.time(); body = {"messages": [{"role": "system", "content": WHO}, {"role": "user", "content": q}], "max_tokens": 80, "temperature": 0.6, "chat_template_kwargs": {"enable_thinking": False}}
            r = json.load(urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{PORT}/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"}), timeout=60)); a = re.sub(r"<think>.*?</think>", "", r["choices"][0]["message"]["content"] or "", flags=re.S).strip(); rows.append([q, a, round(time.time() - t, 1)])
        out[m] = rows; print("==", m); [print(f"  {s:4.1f} s  {q}\n          {a}") for q, a, s in rows]
    except Exception as e: print("==", m, "không chạy được:", e)
    finally: p.terminate(); p.wait()
(ROOT / "ca-truc").mkdir(exist_ok=True); (ROOT / "ca-truc" / "npc-ai.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf8")
