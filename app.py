from flask import Flask, render_template, request
from herb_formula_sources import yibian_yaofang, yibian_yaocai
import time

app = Flask(__name__)
sources = [yibian_yaofang, yibian_yaocai]

def detect_category(name):
    if any(name.endswith(suffix) for suffix in ["湯","丸","散","飲","膏"]):
        return "方劑"
    return "藥材"

def detect_zangfu(text):
    zangfu_map = {
        "肝":["肝","胁痛","目赤","疏泄","怒氣","筋","血熱"],
        "心":["心","心悸","失眠","神志","焦慮","血脈","舌","神昏"],
        "脾":["脾","食少","納呆","腹脹","泄瀉","痰濕","運化","疲倦"],
        "肺":["肺","咳","喘","氣逆","痰多","鼻塞","皮毛"],
        "腎":["腎","腰膝酸軟","耳鳴","遺精","虛勞","骨蒸","尿頻"],
        "胃":["胃","嘔","嘈雜","納差","消化"],
    }
    text = str(text)
    scores = {z:0 for z in zangfu_map}
    for z,kws in zangfu_map.items():
        for kw in kws:
            if kw in text:
                scores[z]+=1
    main = max(scores, key=scores.get)
    return main if scores[main]>0 else ""

def fetch_all(name, category):
    results = []
    for s in sources:
        try:
            data = s.search(name, category)
            if data:
                results.append(data)
        except Exception:
            continue
    if not results:
        return {"功效":"","主治":"","組成":"","禁忌":"","來源摘要":"","來源網址":""}
    def merge_field(key):
        vals = [r.get(key,"") for r in results if r.get(key)]
        seen=set(); out=[]
        for v in vals:
            if v and v not in seen:
                seen.add(v); out.append(v)
        return "；".join(out)
    return {
        "功效": merge_field("功效"),
        "主治": merge_field("主治"),
        "組成": merge_field("組成"),
        "禁忌": merge_field("禁忌"),
        "來源摘要": "、".join(sorted({r.get("來源","") for r in results if r.get("來源")})),
        "來源網址": "；".join(sorted({r.get("網址","") for r in results if r.get("網址")}))
    }

from flask import Flask, render_template, request
app = Flask(__name__)

@app.route('/', methods=['GET','POST'])
def index():
    if request.method=='POST':
        name = request.form.get('name','').strip()
        if not name:
            return render_template('index.html', error='請輸入方劑或藥材名稱', title='中藥方查詢站（醫砭）')
        category = detect_category(name)
        info = fetch_all(name, category)
        info['主調臟腑'] = detect_zangfu(info.get('功效','') + info.get('主治',''))
        info['名稱'] = name; info['類型'] = category
        return render_template('result.html', info=info, title='中藥方查詢站（醫砭）')
    return render_template('index.html', title='中藥方查詢站（醫砭）')

if __name__=='__main__':
    app.run(host='0.0.0.0', port=5000)
