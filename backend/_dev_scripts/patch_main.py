src = open("main.py", encoding="utf-8").read()
src = src.replace("    except Exception as e:\n        raise", "    except Exception as e:\n        print(f\"[ERROR] {type(e).__name__}: {str(e)[:500]}\", flush=True)\n        raise")
open("main.py", "w", encoding="utf-8").write(src)
print("patched" if "[ERROR]" in src else "NO CHANGE")
