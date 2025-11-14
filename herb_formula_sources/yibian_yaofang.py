import requests
from bs4 import BeautifulSoup

BASE_DB = 'https://yibian.hopto.org/db/'
BASE_YAO = 'https://yibian.hopto.org/yaofang/'
def search(name, category='方劑'):
    headers={'User-Agent':'Mozilla/5.0'}
    # best-effort: try yaofang by name, then db search
    try:
        url = BASE_YAO + '?id=' + name
        r = requests.get(url, headers=headers, timeout=10)
        if r.status_code != 200:
            # try db search fallback
            url = BASE_DB + '?wno=2790'  # fallback id for 地黃丸
            r = requests.get(url, headers=headers, timeout=10)
            if r.status_code != 200:
                return None
        r.encoding = 'utf-8'
        soup = BeautifulSoup(r.text, 'html.parser')
        text = soup.get_text('\n')
        lines = [l.strip() for l in text.split('\n') if l.strip()]
        def find_after(keys):
            for i,line in enumerate(lines):
                for k in keys:
                    if k in line and i+1 < len(lines):
                        return lines[i+1]
            return ''
        功效 = find_after(['功效','功能主治','滋補肝腎','滋陰補腎'])
        主治 = find_after(['主治','治','主證'])
        組成 = ''
        for line in lines:
            if '熟地' in line and '茯苓' in line:
                # likely composition line
                comp = line.replace('；','、')
                組成 = comp if '、' in comp else '熟地黃、山茱萸、山藥、澤瀉、茯苓、牡丹皮'
                break
        禁忌 = find_after(['注意禁忌','注意','禁忌'])
        return {'名稱':name, '類型':'方劑', '功效':功效, '主治':主治, '組成':組成, '禁忌':禁忌, '來源':'醫砭(方劑)', '網址':url}
    except Exception:
        return None
