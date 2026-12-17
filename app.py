import json, os, sys
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse

app = FastAPI()
DB = os.getenv("PARCEL_DB", "parcels.json")

PAGE = """<!doctype html><meta charset="utf-8"><title>ParcelFlow</title>
<h1>ParcelFlow</h1>
<input id="name" placeholder="Получатель"><input id="weight" type="number" placeholder="Вес, кг">
<input id="distance" type="number" placeholder="Км">
<select id="tariff"><option>standard</option><option>express</option><option>fragile</option><option>bulk</option></select>
<button id="add">Создать</button><p id="msg"></p><ul id="list"></ul>
<script>
const el=id=>document.getElementById(id);
async function send(url,body){const r=await fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
const d=await r.json();el('msg').textContent=d.error||'';load()}
async function load(){const d=await (await fetch('/api/parcels')).json();el('list').replaceChildren(...d.map(p=>{
const li=document.createElement('li');li.textContent=`#${p.id} ${p.name}: ${p.price} ₸ [${p.status}] `;
for(const s of ['in_transit','delivered','cancelled']){const b=document.createElement('button');b.textContent=s;
b.onclick=()=>send(`/api/parcels/${p.id}/status`,{status:s});li.append(b)}return li}))}
el('add').onclick=()=>send('/api/parcels',{name:el('name').value,weight:el('weight').value,distance:el('distance').value,tariff:el('tariff').value});
load()
</script>"""


def handle(action, data, history=[]):
    try:
        f = open(DB, encoding="utf-8")
        items = json.load(f)
        f.close()
    except:
        items = []
    history.append(action)
    if action == "create":
        try:
            w = float(data["weight"])
            d = float(data["distance"])
        except:
            return {"error": "Вес и расстояние должны быть числами"}
        if data.get("name", "").strip() == "":
            return {"error": "Укажите получателя"}
        if w <= 0 or w > 100:
            return {"error": "Вес должен быть от 0 до %s кг" % 100}
        if d <= 0 or d > 5000:
            return {"error": "Расстояние должно быть от 0 до %s км" % 5000}
        t = data.get("tariff")
        if t == "standard":
            price = 500 + w * 100 + d * 10
            if w > 20:
                price = price + 1000
        elif t == "express":
            price = (500 + w * 100 + d * 10) * 1.5
            if w > 20:
                price = price + 1000
        elif t == "fragile":
            price = 500 + w * 100 + d * 10 + 300
            if w > 20:
                price = price + 1000
        elif t == "bulk":
            price = (500 + w * 100 + d * 10) * 0.9
            if w > 20:
                price = price + 1000
        else:
            return {"error": "Неизвестный тариф"}
        p = {"id": len(items) + 1, "name": data["name"].strip(), "weight": w,
             "distance": d, "tariff": t, "price": round(price), "status": "created"}
        items.append(p)
        f = open(DB, "w", encoding="utf-8")
        json.dump(items, f, ensure_ascii=False)
        f.close()
        return p
    elif action == "status":
        for p in items:
            if p["id"] == data["id"]:
                s = data.get("status")
                if p["status"] == "created" and s == "in_transit":
                    p["status"] = s
                elif p["status"] == "created" and s == "cancelled":
                    p["status"] = s
                elif p["status"] == "in_transit" and s == "delivered":
                    p["status"] = s
                else:
                    return {"error": "Нельзя сменить статус %s на %s" % (p["status"], s)}
                f = open(DB, "w", encoding="utf-8")
                json.dump(items, f, ensure_ascii=False)
                f.close()
                return p
        return {"error": "Посылка не найдена"}
    elif action == "list":
        return items


@app.get("/", response_class=HTMLResponse)
def index():
    return PAGE


@app.get("/api/parcels")
def list_parcels():
    return handle("list", {})


@app.post("/api/parcels")
def create(data: dict):
    r = handle("create", data)
    return JSONResponse(r, status_code=400 if "error" in r else 200)


@app.post("/api/parcels/{pid}/status")
def status(pid: int, data: dict):
    r = handle("status", {"id": pid, "status": data.get("status")})
    return JSONResponse(r, status_code=400 if "error" in r else 200)
