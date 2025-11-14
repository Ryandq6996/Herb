import requests
from bs4 import BeautifulSoup

BASE = 'https://yibian.hopto.org/yaocai/'
def search(name, category='藥材'):
    headers={'User-Agent':'Mozilla/5.0'}
    try:
        url = BASE + '?id=' + name
        r = requests.get(url, headers=headers, timeout=10)
        if r.status_code != 200:
            return None
        r.encoding='utf-8'
        soup = BeautifulSoup(r.text, 'html.parser')
        text = soup.get_text('\n')
        lines = [l.strip() for l in text.split('\n') if l.strip()]
        def find_after(keys):
            for i,line in enumerate(lines):
                for k in keys:
                    if k in line and i+1 < len(lines):
                        return lines[i+1]
            return ''
        功效 = find_after(['功效','功能主治','性味歸經'])
        主治 = find_after(['主治','適應症'])
        組成 = ''
        禁忌 = find_after(['禁忌','注意'])
        return {'名稱':name, '類型':'藥材', '功效':功效, '主治':主治, '組成':組成, '禁忌':禁忌, '來源':'醫砭(本草)', '網址':url}
    except Exception:
        return None
