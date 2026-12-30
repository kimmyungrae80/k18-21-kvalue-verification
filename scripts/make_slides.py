"""발표 영상용 슬라이드 9장을 1920x1080 PNG로 렌더링 (Playwright)"""
import base64, pathlib
from playwright.sync_api import sync_playwright

D = pathlib.Path(__file__).parent / "slides"
img = lambda n: "data:image/png;base64," + base64.b64encode((D / n).read_bytes()).decode()

CSS = """
*{box-sizing:border-box;margin:0;padding:0}
body{width:1920px;height:1080px;background:#F7F6F2;color:#1E2330;font-family:'Noto Sans CJK KR','Noto Sans CJK JP',sans-serif;
 padding:90px 120px;display:flex;flex-direction:column}
.k{font-size:30px;color:#3B6EA8;font-weight:700;letter-spacing:.04em;margin-bottom:18px}
h1{font-size:68px;line-height:1.25;font-weight:800;margin-bottom:34px}
h2{font-size:54px;line-height:1.3;font-weight:800;margin-bottom:30px}
p,li{font-size:36px;line-height:1.6}
ul{padding-left:44px}
li{margin-bottom:14px}
.m{color:#6B7080}
.foot{margin-top:auto;font-size:24px;color:#6B7080;display:flex;justify-content:space-between}
.big{font-size:44px;font-weight:700}
table{border-collapse:collapse;font-size:30px;margin-top:10px;width:100%}
td,th{padding:14px 26px;border-bottom:2px solid #DDD9CF;text-align:left}
th{color:#6B7080;font-weight:600}
.ok{color:#2E7D4F;font-weight:700}.warn{color:#B35C1E;font-weight:700}
.row{display:flex;gap:60px;align-items:center;flex:1}
.row img{max-height:720px;max-width:1120px;border-radius:10px;background:#fff}
.side{flex:1}
.box{background:#fff;border-radius:14px;padding:28px 34px;margin-bottom:22px;border-left:10px solid #3B6EA8}
.box b{font-size:34px}.box p{font-size:30px;line-height:1.5}
"""
FOOT = '<div class="foot"><span>18–21대 대선 데이터 분석 컴피티션 응모작 · 김명래</span><span>{n} / 9</span></div>'

S = [
 f"""<div class="k">18–21대 대선 데이터 분석 컴피티션</div>
 <h1>K값은 무엇을 재는가</h1>
 <p class="big">18~21대 대선 투표지분류기 미분류 패턴,<br>원본 대조 검증</p>
 <p class="m" style="margin-top:40px">공식 발표 수치만 다룹니다. 후보·정당·정책을 평가하지 않습니다.</p>
 <p class="m">github.com/kimmyungrae80/k18-21-kvalue-verification</p>""",
 """<div class="k">질문</div><h2>"18대 K값은 1.5"는 확인할 수 있는 숫자인가?</h2>
 <div class="box"><b>K = (미분류표 A ÷ B) ÷ (분류표 A ÷ B)</b><p>A = 당선자, B = 2위 후보 · K = 1이면 두 후보의 미분류율이 같다</p></div>
 <ul><li>미분류표는 무작위 표본이 아니다 — 분류기가 "읽기 애매한 표"를 골라낸다</li>
 <li>그래서 이 응모작은 <b>원인 판정이 아니라</b>, 숫자가 어디서 왔고 어떻게 계산되는지를 원본으로 확인한다</li></ul>""",
 """<div class="k">검증 방법 (심사 40%)</div><h2>모든 입력 파일을 다섯 겹으로 대조했다</h2>
 <table><tr><th style='width:40%'>대조 기준</th><th style='width:36%'>범위</th><th>결과</th></tr>
 <tr><td>① 파일 내부 항등식</td><td>28개 검사</td><td class="ok">전부 성립</td></tr>
 <tr><td>② 선관위 정보공개 원자료(뉴스타파)</td><td>18대 251곳×32열 · 19대 250곳×25열</td><td class="ok">전부 일치</td></tr>
 <tr><td>③ 선관위 공식 투표구별 결과</td><td>4개 아카이브, 구시군 전수</td><td>18·21대 전부 일치<br>20대 119곳 불일치</td></tr>
 <tr><td>④ 21대 개표상황표 원본 이미지</td><td>무작위 8장, 32개 값</td><td class="ok">32/32 일치</td></tr>
 <tr><td>⑤ 20대 쪽별 판독값</td><td>컬럼 의미 확인 (7곳)</td><td class="ok">비율 중앙값 1.000</td></tr></table>
 <p class="m" style="margin-top:28px">스크립트·실행 기록·파일 해시를 저장소에 모두 공개</p>""",
 """<div class="k">원본 대조에서 찾은 것</div><h2>공개 자료의 문제 3가지를 근거와 함께 기록했다</h2>
 <div class="box"><b>19대 봉화군 — 원자료 소계 행 오류</b><p>소계가 투표구 합보다 2,159표 적음. 투표구 합 22,808 + 거소 139 = 공식 투표수 22,947 (후보별도 일치)</p></div>
 <div class="box" style="border-left-color:#C9822B"><b>20대 파일 — 공식 결과와 119곳 불일치, 연령 컬럼은 이전 선거 값 복사</b><p>→ 공식 결과와 일치하는 129곳만 분석, 연령 분석 제외</p></div>
 <div class="box"><b>21대 파일 — 울릉군 누락</b><p>공식 전국 합계와의 차이(1,814 / 4,351 / 454 / 30 / 5표)가 울릉군 득표와 한 표도 다르지 않음</p></div>""",
 f"""<div class="k">관찰 1</div><div class="row"><img src="{img('fig2_unclassified_rate.png')}"><div class="side">
 <h2 style="font-size:46px">K의 방향은 당락과 연동되지 않는다</h2>
 <p>네 선거 모두 미분류율이 더 높았던 쪽은 같은 정당 계열 후보</p>
 <p class="m" style="margin-top:20px">그래서 당선자 기준 K는<br>18·20대 &gt; 1, 19·21대 &lt; 1</p></div></div>""",
 f"""<div class="k">관찰 2</div><div class="row"><img src="{img('fig1_K_by_method.png')}"><div class="side">
 <h2 style="font-size:46px">집계 방법이 숫자를 바꾼다</h2>
 <p>같은 18대 자료에서</p><ul><li>전국 합산 1.394</li><li>구시군 중앙값 1.467</li><li>Mantel–Haenszel 1.435</li></ul>
 <p class="m">K를 인용할 때는 방법과 기준 후보를 함께 밝혀야 한다</p></div></div>""",
 f"""<div class="k">관찰 3 (18대)</div><div class="row"><img src="{img('fig3_age_quintile.png')}"><div class="side">
 <h2 style="font-size:46px">고령 비중은 미분류율 수준과 강하게 연관</h2>
 <p>60대 이상 비중이 큰 구일수록 두 후보 모두 미분류율 ↑ (ρ = 0.76)</p>
 <p class="m" style="margin-top:20px">하지만 K는 1.17~1.46에 머묾<br>(구시군 단위 생태학적 상관)</p></div></div>""",
 """<div class="k">검증하지 못한 것은 빼고 밝혔다</div><h2>확인할 수 없는 수치는 결론에 쓰지 않았다</h2>
 <ul><li>19대 연령 컬럼 — 원출처 없음 → 제외</li><li>20대 연령 컬럼 — 이전 선거 값 복사 → 제외</li>
 <li>20대 불일치 119곳의 원인 — 원본 단위 확인 불가 → 원인 주장 없음</li>
 <li>원본 이미지 대조는 21대 8장 표본 — 전체 무오류를 주장하지 않음</li>
 <li>미분류의 원인(기표 방식·투표지 상태·판독 기준)은 판정하지 않음</li></ul>""",
 """<div class="k">정리</div><h2>숫자 하나하나를 원본까지 거슬러 확인할 수 있게</h2>
 <ul><li>K는 집계 방법과 기준 후보를 밝혀야 검증 가능한 통계량</li>
 <li>네 선거에서 K의 방향은 당락과 무관, 미분류율 수준은 고령 비중과 연관</li>
 <li>공개 자료 오류 3종을 원본 근거와 함께 문서화</li></ul>
 <p class="big" style="margin-top:40px">github.com/kimmyungrae80/k18-21-kvalue-verification</p>
 <p class="m">코드·결과·검증 기록 전부 공개 · 분석에 AI 도구(Claude) 사용, 모든 수치는 원본으로 대조</p>""",
]
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1920, "height": 1080})
    for i, body in enumerate(S, 1):
        pg.set_content(f"<html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{body}{FOOT.format(n=i)}</body></html>")
        pg.wait_for_timeout(150)
        pg.screenshot(path=str(D / f"s{i:02d}.png"))
    b.close()
print("ok")
