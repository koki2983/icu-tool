#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ICU ツールの計算テスト：期待した値を、教科書的な式から計算して作る。

目的：calc_t.js が比べる「期待した値」を、アプリの計算の写しではなく、式から出す。
      理由：アプリの式を写すと、式そのものの誤りを見つけられないから。
出すもの：
  1. calc_t.js の /*CASES-BEGIN*/ 〜 /*CASES-END*/ の間（テストの手順と期待した値）
  2. calc_cases.md（テストの一覧表）
使い方：python3 calc_expect.py
決まり：
  ・期待した値は、この中の関数（式）だけで計算する。アプリを動かして出た値を写さない。
  ・当院の決まり（希釈・目安の範囲・早見表）と、画面に書いてある係数は「入れた値」として使う。
  ・d は、アプリが表示する小数の桁。比較は最後の 1 桁で ±1 まで許す（丸めの違いは食い違いにしない）。
  ・薬の名前をまたぐ文字で比べない。代わりに、名前のうしろに PAIR（かっこ書きがあってもよい印）を入れるか、名前を含まない部分で比べる。
    理由：アプリは、計算タブの文の中の薬の名前に、少し遅れて相方の名前（例：ヒドロコルチゾン（ソル・コーテフ））を書き足す。
          書き足す前と後のどちらで読んでも同じ結果になるようにしないと、テストが通ったり落ちたりする。
  ・表の行は row（行の文に含まれる文字。リストなら全部を含む行）か row0（1 列目がちょうどその文字）で選ぶ。
"""
import json, math, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
CASES = []
PAIR = '(?:（[^）]*）)?'    # 薬の名前のうしろに、アプリが相方の名前をかっこで書き足していてもよい


class Case:
    def __init__(self, calc, name, inp, formula, src, open_=None):
        self.calc, self.name, self.inp, self.formula, self.src = calc, name, inp, formula, src
        self.open = open_ or ('c=' + calc)
        self.do = []
        CASES.append(self)

    # ---- 手順 ----
    def fill(self, id_, v):
        self.do.append(['fill', id_, '' if v is None else str(v)]); return self

    def sel(self, id_, label):
        self.do.append(['selText', id_, label]); return self

    def click(self, css, note=None):
        self.do.append(['click', css, note or css]); return self

    def click_text(self, box, text):
        self.do.append(['clickText', box, text]); return self

    def opt(self, box, idx, v):
        self.do.append(['opt', box, idx, str(v)]); return self

    def reset(self):
        self.do.append(['reset']); return self

    # ---- 比較 ----
    def _ck(self, d):
        self.do.append(d); return self

    def num(self, label, sel, exp, d, re_=None, row=None, row0=None, col=None, tol=None):
        ck = {'t': 'num', 'label': label, 'sel': sel, 'exp': round(float(exp), 6), 'd': d}
        if re_ is not None: ck['re'] = re_
        if row is not None: ck['row'] = row
        if row0 is not None: ck['row0'] = row0
        if col is not None: ck['col'] = col
        if tol is not None: ck['tol'] = tol
        return self._ck(ck)

    def has(self, label, sel, text, row=None, row0=None, col=None):
        ck = {'t': 'has', 'label': label, 'sel': sel, 'exp': text}
        if row is not None: ck['row'] = row
        if row0 is not None: ck['row0'] = row0
        if col is not None: ck['col'] = col
        return self._ck(ck)

    def nothas(self, label, sel, text):
        return self._ck({'t': 'not', 'label': label, 'sel': sel, 'exp': text})

    def eq(self, label, sel, text):
        return self._ck({'t': 'eq', 'label': label, 'sel': sel, 'exp': text})

    def match(self, label, sel, regex):
        return self._ck({'t': 'match', 'label': label, 'sel': sel, 'exp': regex})

    def hidden(self, label, sel):
        return self._ck({'t': 'hidden', 'label': label, 'sel': sel})

    def card(self, label, key):
        return self._ck({'t': 'card', 'label': label, 'key': key})


# =====================================================================
# 0. 直接リンク（#c=ID）で 22 個のカードが開くか
# =====================================================================
CALC_ID = {'gamma': '__gamma', 'steroid': 'ステロイドカバー', 'pf': 'P/F 比', 'rhythm': '波形の見方', 'rsbi': 'RSBI',
           'dose': '投与量の目安', 'rox': 'ROX', 'pbw': '予測体重', 'nutrition': '栄養：必要', 'harris': 'ハリス',
           'iwl': '不感蒸泄', 'abg': '血液ガス：予測', 'meylon': 'メイロン', 'electrolyte': '電解質の補正',
           'buncr': 'BUN/Cr', 'transfusion': '輸血：予測', 'hemodynamics': '血行動態', 'compat': '配合変化',
           'cop': '膠質浸透圧', 'periop': '周術期', 'fluid': '体液の見える化', 'qtc': 'QTc'}
for _id, _key in CALC_ID.items():
    Case('link', f'#c={_id}', f'リンク #c={_id} で開く', '（計算なし。開くかどうか）', '指示書の CALC_ID の一覧', open_='c=' + _id) \
        .card(f'#c={_id} のカード', _key)

# =====================================================================
# 1. γ 計算（gamma）
# =====================================================================
SRC_G = 'γ計算の定義（γ＝μg/kg/分）。流量（mL/h）＝ 投与量 × 体重 × 60 ÷ 濃度（μg/mL）'
NA = 'ノルアドレナリン（ノルアドリナリン）（5mg/50mL）'


def conc_ug(mg, ml): return mg * 1000 / ml                    # μg/mL
def mlh_gkm(g, kg, mg, ml): return g * kg * 60 / conc_ug(mg, ml)  # γ → mL/h
def gkm_mlh(r, kg, mg, ml): return r * (mg / ml) * 1000 / kg / 60  # mL/h → γ（指示書の式）
def mlh_gkh(d, kg, mg, ml): return d * kg / conc_ug(mg, ml)       # μg/kg/h → mL/h
def mlh_mkh(d, kg, mg, ml): return d * kg / (mg / ml)             # mg/kg/h → mL/h
def mlh_mh(d, mg, ml): return d / (mg / ml)                       # mg/h → mL/h
def mlh_umin(d, u, ml): return d * 60 / (u / ml)                  # 単位/分 → mL/h
def mlh_uh(d, u, ml): return d / (u / ml)                         # 単位/h → mL/h


c = Case('gamma', 'ふつうの値：ノルアド 当院の希釈', '体重 60 kg、登録済み「ノルアドレナリン 5mg/50mL」（当院の希釈）、投与量 0.1 γ',
         '流量 ＝ γ × 体重 × 60 ÷ 濃度（μg/mL）。濃度 ＝ 5 mg × 1000 ÷ 50 mL ＝ 100 μg/mL', SRC_G)
c.fill('wt', 60).sel('drugSel', NA)
c.eq('薬剤量の欄（当院の希釈 5 mg）', '#mg', '5').eq('溶液量の欄（50 mL）', '#ml', '50')
c.fill('dose', 0.1)
c.num('流量 mL/h', '#resN', mlh_gkm(0.1, 60, 5, 50), 2).has('単位', '#resU', 'mL/h')
c.num('濃度 μg/mL', '#concTxt', conc_ug(5, 50), 2, re_=r'濃度：([\d.,]+) μg/mL')
c.num('濃度 mg/mL', '#concTxt', 5 / 50, 3, re_=r'（([\d.,]+) mg/mL）')
c.has('目安の文（0.01〜0.3 γ の中）', '#rangeBox', '目安の範囲内')
for g in (0.02, 0.05, 0.3, 1):
    c.num(f'早見表 {g} γ の mL/h', '#quick', mlh_gkm(g, 60, 5, 50), 2, row0=str(g), col=1)

c = Case('gamma', '境目：目安の範囲（0.01〜0.3 γ）の両側', '体重 60 kg、ノルアド 5mg/50mL、投与量 0.3 → 0.31 → 0.01 → 0.009 γ',
         '流量は上と同じ式。目安の文は、当院の目安 0.01〜0.3 γ の内か外かで決まる（0.3 と 0.01 は内）', SRC_G + '。目安の範囲は当院の登録値')
c.fill('wt', 60).sel('drugSel', NA)
for g, msg in ((0.3, '目安の範囲内'), (0.31, '目安の上限を超えています'), (0.01, '目安の範囲内'), (0.009, '目安の下限より少なめ')):
    c.fill('dose', g).num(f'{g} γ の流量', '#resN', mlh_gkm(g, 60, 5, 50), 2).has(f'{g} γ の目安の文', '#rangeBox', msg)

c = Case('gamma', '逆向き：mL/h → γ（手入力）', '体重 50 kg、手入力 3 mg / 50 mL、「mL/h → 投与量」、流量 5 mL/h',
         'γ ＝ 流量（mL/h）× 濃度（mg/mL）× 1000 ÷ 体重 ÷ 60', SRC_G)
c.fill('wt', 50).fill('mg', 3).fill('ml', 50).click('#modeB', 'mL/h→投与量').fill('rate', 5)
c.num('投与量 γ', '#resN', gkm_mlh(5, 50, 3, 50), 3).has('単位', '#resU', 'μg/kg/min')
c.num('濃度 μg/mL', '#concTxt', conc_ug(3, 50), 2, re_=r'濃度：([\d.,]+) μg/mL')

c = Case('gamma', '単位の切り替え：μg/kg/h（フェンタニル 当院の希釈）', '体重 60 kg、登録済み「フェンタニル 0.5mg/50mL」、0.5 → 2 μg/kg/h、逆向き 6 mL/h',
         '流量 ＝ 投与量（μg/kg/h）× 体重 ÷ 濃度（μg/mL）。濃度 10 μg/mL。登録の目安「60 kg で 3〜12 mL/h」とも合うはず', SRC_G + '。希釈と目安は当院の登録値')
c.fill('wt', 60).sel('drugSel', 'フェンタニル（0.5mg/50mL）').has('単位が μg/kg/h に変わる', '#doseUnit', 'μg/kg/h')
c.fill('dose', 0.5).num('0.5 μg/kg/h の流量', '#resN', mlh_gkh(0.5, 60, 0.5, 50), 2)
c.fill('dose', 2).num('2 μg/kg/h の流量', '#resN', mlh_gkh(2, 60, 0.5, 50), 2)
c.has('登録の目安の文', '#rangeBox', '60 kg で 3〜12 mL/h')
c.click('#modeB', 'mL/h→投与量').fill('rate', 6).num('6 mL/h の投与量 μg/kg/h', '#resN', 6 * conc_ug(0.5, 50) / 60, 2)

c = Case('gamma', '単位の切り替え：mg/kg/h（プロポフォール・ミダゾラム 当院の希釈）', '体重 60 kg、「プロポフォール 1%（1000mg/100mL）」1 → 3 mg/kg/h、「ドルミカム（10mg/20mL）」0.05 mg/kg/h',
         '流量 ＝ 投与量（mg/kg/h）× 体重 ÷ 濃度（mg/mL）', SRC_G + '。希釈は当院の登録値')
c.fill('wt', 60).sel('drugSel', 'プロポフォール（ディプリバン）1%（1000mg/100mL）').has('単位', '#doseUnit', 'mg/kg/h')
c.fill('dose', 1).num('1 mg/kg/h の流量', '#resN', mlh_mkh(1, 60, 1000, 100), 2)
c.num('濃度 mg/mL', '#concTxt', 1000 / 100, 3, re_=r'（([\d.,]+) mg/mL）')
c.fill('dose', 3).num('3 mg/kg/h の流量', '#resN', mlh_mkh(3, 60, 1000, 100), 2)
c.sel('drugSel', 'ドルミカム（ミダゾラム）（10mg/20mL）').fill('dose', 0.05).num('ミダゾラム 0.05 mg/kg/h の流量', '#resN', mlh_mkh(0.05, 60, 10, 20), 2)

c = Case('gamma', '単位の切り替え：mg/h（体重なし）', '体重 空欄、手入力 50 mg / 100 mL、単位 mg/h、2 mg/h。逆向き 10 mL/h',
         '流量 ＝ 投与量（mg/h）÷ 濃度（mg/mL）。体重は使わない', SRC_G)
c.fill('mg', 50).fill('ml', 100).sel('unitSel', 'mg/h').fill('dose', 2)
c.num('2 mg/h の流量', '#resN', mlh_mh(2, 50, 100), 2)
c.click('#modeB', 'mL/h→投与量').fill('rate', 10).num('10 mL/h の投与量 mg/h', '#resN', 10 * 50 / 100, 2)

c = Case('gamma', '単位の切り替え：単位/分（ピトレシン 当院の希釈・体重なし）', '体重 空欄、登録済み「ピトレシン 20単位/20mL」、0.03 単位/分。逆向き 1.2 mL/h',
         '流量 ＝ 投与量（単位/分）× 60 ÷ 濃度（単位/mL）。濃度 1 単位/mL', SRC_G + '。希釈は当院の登録値')
c.sel('drugSel', 'ピトレシン（バソプレシン）（20単位/20mL）').fill('dose', 0.03)
c.num('0.03 単位/分 の流量', '#resN', mlh_umin(0.03, 20, 20), 2)
c.num('濃度 単位/mL', '#concTxt', 20 / 20, 3, re_=r'濃度：([\d.,]+) 単位/mL').has('目安の文', '#rangeBox', '目安の範囲内')
for u in (0.01, 0.04):
    c.num(f'早見表 {u} 単位/分 の mL/h', '#quick', mlh_umin(u, 20, 20), 2, row0=str(u), col=1)
c.click('#modeB', 'mL/h→投与量').fill('rate', 1.2).num('1.2 mL/h の投与量 単位/分', '#resN', 1.2 * (20 / 20) / 60, 3)

c = Case('gamma', '単位の切り替え：単位/h（体重なし）', '体重 空欄、手入力 10000 単位 / 50 mL、単位 単位/h、600 単位/h',
         '流量 ＝ 投与量（単位/h）÷ 濃度（単位/mL）。濃度 200 単位/mL', SRC_G)
c.fill('mg', 10000).fill('ml', 50).sel('unitSel', '単位/h').fill('dose', 600)
c.num('600 単位/h の流量', '#resN', mlh_uh(600, 10000, 50), 2)
c.num('濃度 単位/mL', '#concTxt', 10000 / 50, 3, re_=r'濃度：([\d.,]+) 単位/mL')

c = Case('gamma', '境目：小さい体重・大きい体重・空欄・0', '体重 3 kg（1 mg/50 mL、0.05 γ）→ 150 kg（5 mg/50 mL、0.3 γ）→ 体重 空欄 → 投与量 0 → 溶液量 0',
         '流量は同じ式。体重・投与量・溶液量が空欄か 0 のときは、数を出さない（「－」）', SRC_G)
c.fill('wt', 3).fill('mg', 1).fill('ml', 50).fill('dose', 0.05).num('3 kg の流量', '#resN', mlh_gkm(0.05, 3, 1, 50), 2)
c.fill('wt', 150).fill('mg', 5).fill('dose', 0.3).num('150 kg の流量', '#resN', mlh_gkm(0.3, 150, 5, 50), 2)
c.fill('wt', '').eq('体重 空欄', '#resN', '－')
c.fill('wt', 60).fill('dose', 0).eq('投与量 0', '#resN', '－')
c.fill('dose', 0.1).fill('ml', 0).eq('溶液量 0', '#resN', '－').has('濃度の表示', '#concTxt', '濃度：－')

# 当院の登録済みの希釈 17 個：作り方（当院の決まり）から濃度を出し、60 kg・目安の下限での流量を確かめる
#   (選ぶ名前, 薬の量, 総量 mL, 単位, 目安の下限, 作り方)
PRESETS = [
    ('ノルアドレナリン（ノルアドリナリン）（5mg/50mL）', 5, 50, 'gkm', 0.01, '1 mg/1 mL を 5A ＋ 生食 45 mL'),
    ('ドパミン 0.3%（イノバン）（150mg/50mL）', 150, 50, 'gkm', 1, '0.3% シリンジ 150 mg/50 mL'),
    ('ドパミン 0.1%（イノバン）（200mg/200mL）', 200, 200, 'gkm', 1, '0.1% バッグ 200 mg/200 mL'),
    ('ドブタミン 0.3%（ドブトレックス・DOB）（150mg/50mL）', 150, 50, 'gkm', 1, '0.3% シリンジ 150 mg/50 mL'),
    ('オノアクト（ランジオロール）（150mg/50mL）', 150, 50, 'gkm', 1, '50 mg を 3V ＋ 生食 50 mL'),
    ('ノルアドレナリン（ノルアドリナリン）1A＋生食19mL（1mg/20mL）', 1, 20, 'gkm', 0.01, '1 mg/1 mL を 1A ＋ 生食 19 mL'),
    ('ノルアドレナリン（ノルアドリナリン）2A＋生食38mL（2mg/40mL）', 2, 40, 'gkm', 0.01, '1 mg/1 mL を 2A ＋ 生食 38 mL'),
    ('ノルアドレナリン（ノルアドリナリン）3A＋生食47mL（3mg/50mL）', 3, 50, 'gkm', 0.01, '1 mg/1 mL を 3A ＋ 生食 47 mL'),
    ('ノルアドレナリン（ノルアドリナリン）1A＋生食49mL（1mg/50mL）', 1, 50, 'gkm', 0.01, '1 mg/1 mL を 1A ＋ 生食 49 mL'),
    ('ピトレシン（バソプレシン）（20単位/20mL）', 20, 20, 'umin', 0.01, '20 単位/1 mL を 1A ＋ 生食 19 mL'),
    ('ニカルジピン（ペルジピン）原液（10mg/10mL）', 10, 10, 'gkm', 0.5, '原液 10 mg/10 mL'),
    ('ニカルジピン（ペルジピン）2倍希釈（10mg/20mL）', 10, 20, 'gkm', 0.5, '10 mg ＋ 生食 10 mL'),
    ('プロポフォール（ディプリバン）1%（1000mg/100mL）', 1000, 100, 'mkh', 0.3, '1% 製剤 1 g/100 mL'),
    ('プレセデックス（デクスメデトミジン）（0.2mg/50mL）', 0.2, 50, 'gkh', 0.2, '200 μg/50 mL'),
    ('フェンタニル（0.5mg/50mL）', 0.5, 50, 'gkh', 0.5, '0.5 mg/10 mL を 1A ＋ 生食 40 mL'),
    ('ドルミカム（ミダゾラム）（10mg/20mL）', 10, 20, 'mkh', 0.02, '10 mg/2 mL を 1A ＋ 生食 18 mL'),
    ('ドルミカム（ミダゾラム）1A＋生食8mL（10mg/10mL）', 10, 10, 'mkh', 0.02, '10 mg/2 mL を 1A ＋ 生食 8 mL'),
]
c = Case('gamma', '当院の登録済みの希釈 17 個：濃度と、60 kg・目安の下限での流量', '体重 60 kg。登録済みの希釈を 1 つずつ選び、投与量に目安の下限を入れる。作り方（当院の決まり）：' + '／'.join(f'{n.split("（")[0]}＝{how}' for n, _, _, _, _, how in PRESETS),
         '濃度 ＝ 薬の量 ÷ 総量（作り方から計算）。流量は単位ごとの式（γ：× 体重 × 60 ÷ 濃度、μg/kg/h・mg/kg/h：× 体重 ÷ 濃度、単位/分：× 60 ÷ 濃度）。目安の下限では「目安の範囲内」と出る', SRC_G + '。作り方と目安の下限は当院の登録値')
c.fill('wt', 60)
for name, amt, vol, unit, lo, how in PRESETS:
    short = name.split('（')[0] + ' ' + name.split('（')[-1].rstrip('）')
    c.sel('drugSel', name).fill('dose', lo)
    if unit == 'umin':
        c.num(f'{short} の濃度 単位/mL', '#concTxt', amt / vol, 3, re_=r'濃度：([\d.,]+) 単位/mL')
        flow = mlh_umin(lo, amt, vol)
    else:
        c.num(f'{short} の濃度 μg/mL', '#concTxt', conc_ug(amt, vol), 2, re_=r'濃度：([\d.,]+) μg/mL')
        flow = {'gkm': mlh_gkm, 'gkh': mlh_gkh, 'mkh': mlh_mkh}[unit](lo, 60, amt, vol)
    c.num(f'{short} の流量（下限 {lo}）', '#resN', flow, 2).has(f'{short} の目安の文', '#rangeBox', '目安の範囲内')

# =====================================================================
# 2. 薬剤別の投与量の目安（γ 表）（dose）… 当院の希釈を入れた値として、60 kg での mL/h を確かめる
# =====================================================================
DT = '#p-calc details:has(> .body > table.dose)'   # γ 表のカード（表が 3 つ入っている）
SRC_D = SRC_G + '。希釈は表に書いてある当院の希釈'
LB = r'(?<![\d.])'   # 「0.1γ」を「1γ」と読み違えないための印

c = Case('dose', '表 1：昇圧薬・強心薬（60 kg）', '体重 60 kg。各行の希釈（当院）：ノルアド 100／50／60／20 μg/mL、ボスミン 20 μg/mL、ドパミン 3,000／1,000 μg/mL、ドブタミン 3,000 μg/mL、ピトレシン 1 単位/mL',
         'mL/h ＝ γ × 60 kg × 60 ÷ 濃度（μg/mL）。ピトレシンは 単位/分 × 60 ÷ 濃度（単位/mL）', SRC_D)
for name, key, conc, doses in (('ノルアド 5mg/50mL', '／5mg/50mL', conc_ug(5, 50), (0.05, 0.1, 0.3)),
                               ('ノルアド 1A・2A 希釈', '1A・2A 希釈', 50, (0.05, 0.1, 0.3)),
                               ('ノルアド 3A/50mL', '3A/50mL', conc_ug(3, 50), (0.05, 0.1, 0.3)),
                               ('ノルアド 1A/50mL', '／1A/50mL', conc_ug(1, 50), (0.05, 0.1, 0.3)),
                               ('ボスミン 1mg/50mL', '／1mg/50mL', conc_ug(1, 50), (0.05, 0.1)),
                               ('ドパミン 0.3%', ['ドパミン', '0.3%'], conc_ug(150, 50), (3, 5, 10)),
                               ('ドパミン 0.1%', ['ドパミン', '0.1%'], conc_ug(200, 200), (3, 5, 10)),
                               ('ドブタミン 0.3%', ['ドブタミン', '0.3%'], conc_ug(150, 50), (3, 5, 10))):
    for g in doses:
        gs = str(g).replace('.', r'\.')
        c.num(f'{name}：{g}γ', DT, g * 60 * 60 / conc, 2, re_=LB + gs + r'γ → (\d+(?:\.\d+)?)', row=key)
for u in (0.02, 0.03):
    c.num(f'ピトレシン：{u} 単位/分', DT, mlh_umin(u, 20, 20), 2, re_=str(u).replace('.', r'\.') + r'単位/分 → (\d+(?:\.\d+)?)', row='／1A＋生食19mL')

c = Case('dose', '表 2：血管拡張薬・抗不整脈薬（60 kg）', '体重 60 kg。各行の希釈（当院）：オノアクト 3,000 μg/mL、ペルジピン原液 1,000／2 倍希釈 500 μg/mL、ミリスロール 500 μg/mL、ニトロール 0.5 mg/mL',
         'mL/h ＝ γ × 60 kg × 60 ÷ 濃度（μg/mL）。ニトロールは mg/h ÷ 濃度（mg/mL）', SRC_D)
for name, key, conc, doses in (('オノアクト 150mg/50mL', ['オノアクト', '150mg/50mL'], conc_ug(150, 50), (1, 5, 10)),
                               ('ペルジピン 原液', '原液 10mg/10mL', conc_ug(10, 10), (1, 2, 4)),
                               ('ペルジピン 2 倍希釈', '2 倍希釈 10mg/20mL', conc_ug(10, 20), (1, 2)),
                               ('ミリスロール 50mg/100mL', '／50mg/100mL', conc_ug(50, 100), (0.5, 1))):
    for g in doses:
        gs = str(g).replace('.', r'\.')
        c.num(f'{name}：{g}γ', DT, g * 60 * 60 / conc, 2, re_=LB + gs + r'γ → (\d+(?:\.\d+)?)', row=key)
c.num('ニトロール 50mg/100mL：2 mg/h', DT, mlh_mh(2, 50, 100), 2, re_=r'2mg/h → (\d+(?:\.\d+)?) mL/h', row='2mg/h →')

c = Case('dose', '表 3：鎮痛・鎮静薬（60 kg）', '体重 60 kg。各行の希釈（当院）：ディプリバン 10 mg/mL、プレセデックス 4 μg/mL、ドルミカム 0.5 mg/mL。目安の範囲は表の値',
         'mL/h ＝ 投与量 × 60 kg ÷ 濃度。範囲は、目安の下限と上限を同じ式に入れる', SRC_D)
for name, key, f, mid, lo, hi, unit in (('ディプリバン 1g/100mL', '／1g/100mL', lambda d: mlh_mkh(d, 60, 1000, 100), 1, 0.3, 3, 'mg/kg/h'),
                                        ('プレセデックス 200μg/50mL', '／200μg/50mL', lambda d: mlh_gkh(d, 60, 0.2, 50), 0.4, 0.2, 0.7, 'μg/kg/h'),
                                        ('ドルミカム 1A＋生食18mL', '／1A＋生食18mL', lambda d: mlh_mkh(d, 60, 10, 20), 0.05, 0.02, 0.1, 'mg/kg/h')):
    ms = str(mid).replace('.', r'\.')
    c.num(f'{name}：{mid} {unit}', DT, f(mid), 2, re_=ms + ' ' + unit + r' → (\d+(?:\.\d+)?) mL/h', row=key)
    c.num(f'{name}：範囲の下（{lo}）', DT, f(lo), 2, re_=r'範囲は (\d+(?:\.\d+)?)〜', row=key)
    c.num(f'{name}：範囲の上（{hi}）', DT, f(hi), 2, re_=r'範囲は [\d.]+〜(\d+(?:\.\d+)?) mL/h', row=key)

# =====================================================================
# 3. ステロイドカバー（steroid）
# =====================================================================
EQ = {'プレドニゾロン': 5, 'メチルプレドニゾロン': 4, 'ヒドロコルチゾン': 20, 'デキサメタゾン': 0.75, 'ベタメタゾン': 0.75,
      'トリアムシノロン': 4, 'コルチゾン': 25}                    # プレドニゾロン 5 mg と同じ強さの量（mg）
ROWKEY = {'プレドニゾロン': 'プレドニゾロン錠', 'メチルプレドニゾロン': 'ソル・メドロール', 'ヒドロコルチゾン': '水溶性ハイドロコートン',
          'デキサメタゾン': 'デキサート', 'ベタメタゾン': 'セレスタミン', 'トリアムシノロン': 'レダコート', 'コルチゾン': ['コートン', 'あり（0.8）']}   # 換算の表の行を選ぶ文字
SELKEY = {'プレドニゾロン': 'プレドニゾロン（プレドニン）', 'メチルプレドニゾロン': 'メチルプレドニゾロン', 'ヒドロコルチゾン': 'ヒドロコルチゾン',
          'デキサメタゾン': 'デキサメタゾン', 'ベタメタゾン': 'ベタメタゾン', 'トリアムシノロン': 'トリアムシノロン', 'コルチゾン': 'コルチゾン（コートン）'}
SRC_S = '糖質コルチコイドの力価換算表（ヒドロコルチゾン 20 ＝ コルチゾン 25 ＝ プレドニゾロン 5 ＝ メチルプレドニゾロン 4 ＝ トリアムシノロン 4 ＝ デキサメタゾン 0.75 ＝ ベタメタゾン 0.75。画面の説明と同じ）'
SRC_SC = 'ステロイドカバーの量：Coursin & Wood, JAMA 2002（小手術 25、中 50〜75、大 100〜150 mg/日）。重症 200 mg/日 は敗血症の指針。対象の目安（プレドニゾロン 5 mg/日 以上 × 3 週間以上）は画面の説明'


def psl_eq(drug, mg): return mg / EQ[drug] * 5
def sdig(v): return 0 if v >= 100 else (1 if v >= 10 else 2)     # アプリの表示の桁（100 以上は整数、10 以上は小数 1 桁、それ未満は 2 桁）


c = Case('steroid', 'ふつうの値：デキサメタゾン 1.5 mg・3 週間以上・大きい手術', 'デキサメタゾン 1.5 mg/日、3 週間以上、大きい手術',
         'プレドニゾロン換算 ＝ 量 ÷ 0.75 × 5 ＝ 10 mg。ヒドロコルチゾン換算 ＝ × 4 ＝ 40 mg。ほかの薬の同じ強さの量 ＝ プレドニゾロン換算 ÷ 5 × その薬の等価量', SRC_S + '／' + SRC_SC)
c.sel('stDrug', SELKEY['デキサメタゾン']).fill('stDose', 1.5).click('#stDur [data-v="ge"]', '3週間以上').click('#stSit [data-v="major"]', '大きい手術')
p = psl_eq('デキサメタゾン', 1.5)
c.num('プレドニゾロン換算', '#stPsl', p, sdig(p)).num('ヒドロコルチゾン換算', '#stSub', p * 4, sdig(p * 4), re_='ヒドロコルチゾン' + PAIR + r' ([\d.]+) mg/日')
c.has('① 対象か（5 mg 以上 × 3 週間以上）', '#stJudge', '対象になる').has('② 大きい手術の量', '#stCover', '100〜150 mg/日')
c.match('塩分をためる作用の注意（デキサメタゾン）', '#stCover', 'デキサメタゾン' + PAIR + 'には塩分と水をためる作用がない')
for drug in EQ:
    v = p / 5 * EQ[drug]
    c.num(f'換算の表：{drug}', '#stTbl', v, sdig(v), row=ROWKEY[drug], col=1)

c = Case('steroid', '力価換算：7 つの薬の等価量 → すべてプレドニゾロン 5 mg', '各薬を等価量で入れる：プレドニゾロン 5、メチルプレドニゾロン 4、ヒドロコルチゾン 20、デキサメタゾン 0.75、ベタメタゾン 0.75、トリアムシノロン 4、コルチゾン 25 mg',
         'プレドニゾロン換算 ＝ 量 ÷ その薬の等価量 × 5。等価量を入れれば、どれも 5 mg になる', SRC_S)
for drug, e in EQ.items():
    c.sel('stDrug', SELKEY[drug]).fill('stDose', e).num(f'{drug} {e} mg → プレドニゾロン換算', '#stPsl', 5, 2)
c.click_text('#stChips', 'セレスタミン 1 錠')
p = psl_eq('ベタメタゾン', 0.25)
c.num('セレスタミン 1 錠（ベタメタゾン 0.25 mg）→ プレドニゾロン換算', '#stPsl', p, 2)
c.num('セレスタミン 1 錠 → ヒドロコルチゾン換算', '#stSub', p * 4, 2, re_='ヒドロコルチゾン' + PAIR + r' ([\d.]+) mg/日')

c = Case('steroid', '境目：対象かどうか（5 mg・3 週間）の両側', 'プレドニゾロン 5 mg × 3 週間以上 → 4.9 mg × 3 週間以上 → 20 mg × 3 週間未満 → 10 mg × 最近やめた',
         '対象の目安：プレドニゾロン換算 5 mg/日 以上を 3 週間以上', SRC_SC)
c.sel('stDrug', SELKEY['プレドニゾロン']).fill('stDose', 5).click('#stDur [data-v="ge"]', '3週間以上').has('5 mg × 3 週間以上', '#stJudge', '対象になる：')
c.fill('stDose', 4.9).has('4.9 mg × 3 週間以上', '#stJudge', '可能性は低いが、否定はできない')
c.fill('stDose', 20).click('#stDur [data-v="lt"]', '3週間未満').has('20 mg × 3 週間未満', '#stJudge', '可能性は低い：3 週間未満')
c.fill('stDose', 10).click('#stDur [data-v="off"]', '最近やめた').has('10 mg × 最近やめた', '#stJudge', '対象になりうる')
c.fill('stDose', '').eq('量 空欄', '#stPsl', '－')

c = Case('steroid', '量の目安：状況ごと（プレドニゾロン 10 mg・3 週間以上）', 'プレドニゾロン 10 mg/日、3 週間以上、状況を 絶食 → 小 → 中 → 大 → 重症 と替える。最後に 40 mg と 30 mg で大きい手術',
         'ヒドロコルチゾン換算 ＝ 10 × 4 ＝ 40 mg/日。カバーの量：小 25 mg、中 50〜75、大 100〜150、重症 200 mg/日。ふだんの量がカバーの量を超える人（40 mg ＝ 160 mg/日）は追加不要、超えない人（30 mg ＝ 120 mg/日）は目安を出す',
         SRC_SC)
c.sel('stDrug', SELKEY['プレドニゾロン']).fill('stDose', 10).click('#stDur [data-v="ge"]', '3週間以上')
c.click('#stSit [data-v="npo"]', '絶食').num('絶食：同じ強さの点滴の量', '#stCover', 40, 1, re_='ヒドロコルチゾン' + PAIR + r'なら ([\d.]+) mg/日')
c.click('#stSit [data-v="minor"]', '小手術').match('小さい手術（ヒドロコルチゾン 25 mg）', '#stCover', 'ヒドロコルチゾン' + PAIR + ' 25 mg')
c.click('#stSit [data-v="mod"]', '中くらいの手術').has('中くらいの手術', '#stCover', '50〜75 mg/日')
c.click('#stSit [data-v="major"]', '大きい手術').has('大きい手術', '#stCover', '100〜150 mg/日')
c.click('#stSit [data-v="crit"]', '重症').has('重症', '#stCover', '200 mg/日')
c.click('#stSit [data-v="major"]', '大きい手術').fill('stDose', 40).has('40 mg（160 mg/日）で大きい手術', '#stCover', '追加は要らないことが多い')
c.num('40 mg のヒドロコルチゾン換算', '#stCover', 160, 0, re_='ヒドロコルチゾン' + PAIR + r'換算 ([\d.]+) mg/日')
c.fill('stDose', 30).nothas('30 mg（120 mg/日）で大きい手術', '#stCover', '追加は要らないことが多い').has('30 mg で大きい手術の目安', '#stCover', '100〜150 mg/日')

# =====================================================================
# 4. P/F 比・A-aDO2（pf）
# =====================================================================
SRC_PF = 'P/F 比 ＝ PaO₂ ÷ FiO₂（小数）。ARDS のベルリン定義（2012）：軽症 200 < P/F ≦ 300、中等症 100 < P/F ≦ 200、重症 P/F ≦ 100（PEEP 5 以上）'
SRC_AA = '肺胞気式：PAO₂ ＝ FiO₂ ×（760 − 47）− PaCO₂ ÷ 0.8。A-aDO₂ ＝ PAO₂ − PaO₂。room air の上限 ＝ 年齢 ÷ 4 ＋ 4。酸素投与中の上限（FiO₂ の％の数字）は画面の説明の決まり'


def pf(o, f_pct): return o / (f_pct / 100)
def pao2(f_pct, co2): return f_pct / 100 * 713 - co2 / 0.8


c = Case('pf', 'ふつうの値：PaO₂ 80・FiO₂ 40%・PEEP 5', 'PaO₂ 80 mmHg、FiO₂ 40%、PEEP 5 → PEEP 4', 'P/F ＝ 80 ÷ 0.40 ＝ 200（中等症の上の境目）', SRC_PF)
c.fill('pfO', 80).fill('pfF', 40).fill('pfP', 5)
c.num('P/F 比', '#pfN', pf(80, 40), 0).has('重症度の文', '#pfNote', '中等症 ARDS').has('PEEP 5 の文', '#pfNote', '（5 以上）で評価できます')
c.fill('pfP', 4).has('PEEP 4 の文', '#pfNote', '5 未満')

c = Case('pf', '境目：100・200・300 の両側', 'FiO₂ 50% で PaO₂ を 50 → 50.5 → 100 → 100.5 → 150 → 150.5 と替える',
         'P/F ＝ PaO₂ ÷ 0.50 ＝ 100／101／200／201／300／301。100 以下は重症、200 以下は中等症、300 以下は軽症、300 超は基準外', SRC_PF)
c.fill('pfF', 50)
for o, msg in ((50, '重症 ARDS'), (50.5, '中等症 ARDS'), (100, '中等症 ARDS'), (100.5, '軽症 ARDS'), (150, '軽症 ARDS'), (150.5, '300 を超えています')):
    c.fill('pfO', o).num(f'PaO₂ {o} の P/F', '#pfN', pf(o, 50), 0).has(f'PaO₂ {o} の重症度', '#pfNote', msg)

c = Case('pf', '単位の切り替え：FiO₂ を小数で入れる・room air・100%', 'PaO₂ 80・FiO₂ 0.4（小数）→ PaO₂ 95・FiO₂ 21 → PaO₂ 60・FiO₂ 100',
         'FiO₂ は 0.4 でも 40 でも同じ。80 ÷ 0.4 ＝ 200、95 ÷ 0.21 ＝ 452、60 ÷ 1.0 ＝ 60', SRC_PF)
c.fill('pfO', 80).fill('pfF', 0.4).num('FiO₂ 0.4 の P/F', '#pfN', 80 / 0.4, 0)
c.fill('pfO', 95).fill('pfF', 21).num('room air の P/F', '#pfN', pf(95, 21), 0).has('room air の文', '#pfNote', '300 を超えています')
c.fill('pfO', 60).fill('pfF', 100).num('FiO₂ 100% の P/F', '#pfN', pf(60, 100), 0).has('FiO₂ 100% の文', '#pfNote', '重症 ARDS')

c = Case('pf', 'A-aDO₂：room air と酸素投与中', 'FiO₂ 21・PaCO₂ 40・40 歳で PaO₂ 80 → 90。年齢 空欄。PaO₂ 55・PaCO₂ 70。PaO₂ 100・FiO₂ 60・PaCO₂ 40',
         'PAO₂ ＝ 0.21 × 713 − 40 ÷ 0.8 ＝ 99.7。A-aDO₂ ＝ 99.7 − 80 ＝ 19.7（40 歳の上限 14 を超える → 開大）。PaO₂ 90 なら 9.7（正常範囲）', SRC_AA)
c.fill('pfO', 80).fill('pfF', 21).fill('pfC', 40).fill('pfAge', 40)
c.num('PAO₂', '#aaSub', pao2(21, 40), 0, re_=r'＝ ([\d.,]+)\s*→').num('A-aDO₂（PaO₂ 80）', '#aaN', pao2(21, 40) - 80, 0)
c.num('40 歳の上限', '#aaNote', 40 / 4 + 4, 0, re_=r'上限 ([\d.]+)').has('判定（19.7 > 14）', '#aaNote', '開大')
c.fill('pfO', 90).num('A-aDO₂（PaO₂ 90）', '#aaN', pao2(21, 40) - 90, 0).has('判定（9.7 ≦ 14）', '#aaNote', '正常範囲')
c.fill('pfAge', '').fill('pfO', 55).fill('pfC', 70)
c.num('A-aDO₂（PaO₂ 55・PaCO₂ 70）', '#aaN', pao2(21, 70) - 55, 0).has('判定（正常なのに PaO₂ が低い）', '#aaNote', '換気が足りない')
c.fill('pfO', 100).fill('pfF', 60).fill('pfC', 40)
c.num('A-aDO₂（FiO₂ 60%）', '#aaN', pao2(60, 40) - 100, 0).has('判定（277.8 > 60）', '#aaNote', '開大')

c = Case('pf', '当院の早見表：鼻カニューラの流量 → FiO₂', '「鼻カニューラ」で 3 L → 5 L、「room air」。PaO₂ 80', '早見表（画面の表）：鼻カニューラ 3 L ＝ 32%、5 L ＝ 40%、room air ＝ 21%。P/F ＝ 80 ÷ 0.32 ＝ 250',
         SRC_PF + '。流量と FiO₂ の対応は画面の早見表')
c.fill('pfO', 80).click_text('#pfDev', '鼻カニューラ').click_text('#pfFlow', '3 L')
c.eq('3 L の FiO₂ 欄', '#pfF', '32').num('3 L の P/F', '#pfN', pf(80, 32), 0).has('推定値の注意', '#pfNote', 'FiO₂ は推定値')
c.click_text('#pfFlow', '5 L').eq('5 L の FiO₂ 欄', '#pfF', '40').num('5 L の P/F', '#pfN', pf(80, 40), 0)
c.click_text('#pfDev', 'room air').eq('room air の FiO₂ 欄', '#pfF', '21').num('room air の P/F', '#pfN', pf(80, 21), 0)

c = Case('pf', '境目：空欄・範囲外', 'PaO₂ 空欄・FiO₂ 40 → PaO₂ 80・FiO₂ 15（21 未満）→ FiO₂ 0', 'PaO₂ が無い、FiO₂ が 21% 未満のときは数を出さない（「－」）', SRC_PF)
c.fill('pfF', 40).eq('PaO₂ 空欄', '#pfN', '－')
c.fill('pfO', 80).fill('pfF', 15).eq('FiO₂ 15%', '#pfN', '－')
c.fill('pfF', 0).eq('FiO₂ 0', '#pfN', '－')

# =====================================================================
# 5. 波形の見方（rhythm）… 開くことと分岐だけ
# =====================================================================
c = Case('rhythm', '分岐 1：脈が触れない', '1 で「触れない」を選ぶ', '（計算なし）脈が触れない → 心停止として対応', 'ACLS の考え方（波形より先に脈）')
c.click('#p-calc .rq[data-k="pulse"] .drc[data-v="none"]', '脈：触れない').has('結果', '#rhyRes', '心停止として対応')
c = Case('rhythm', '分岐 2：狭い QRS・速い・不規則・P 波なし', '脈 安定、心拍数 100〜150、QRS 狭い、RR ばらばら、P 波なし。そのあと「最初から」', '（計算なし）狭い QRS の不規則な頻拍で P 波なし → 心房細動', '心電図の読み方の基本')
for k, v in (('pulse', 'ok'), ('rate', 'fast'), ('qrs', 'narrow'), ('rr', 'irreg'), ('p', 'none')):
    c.click(f'#p-calc .rq[data-k="{k}"] .drc[data-v="{v}"]', f'{k}:{v}')
c.has('結果', '#rhyRes', '心房細動の可能性').click('#rhyClr', '最初から').hidden('「最初から」で結果が消える', '#rhyRes')

# =====================================================================
# 6. RSBI（rsbi）
# =====================================================================
SRC_R = 'RSBI ＝ 呼吸数 ÷ 1 回換気量（L）。Yang & Tobin, NEJM 1991（105 未満で離脱成功が多い）。80・150 の区切りは画面の文の決まり'
c = Case('rsbi', 'ふつうの値：25 回・350 mL', '呼吸数 25、1 回換気量 350 mL。そのあと 0.35（L で入れる）', 'RSBI ＝ 25 ÷ 0.35 ＝ 71.4', SRC_R)
c.fill('rsR', 25).fill('rsV', 350).num('RSBI', '#rsN', 25 / 0.35, 0).has('判定', '#rsNote', '80 未満').num('L に直した換気量', '#rsSub', 0.35, 2, re_=r'÷ ([\d.]+) L')
c.fill('rsV', 0.35).num('L で入れたときの RSBI', '#rsN', 25 / 0.35, 0)
c = Case('rsbi', '境目：80・105・150 の両側', '（呼吸数／換気量）19/250、20/250、26/250、21/200、29/200、30/200',
         'RSBI ＝ 76／80／104／105／145／150。80 未満、80〜105、105 以上、150 以上で文が変わる（80・105・150 ちょうどは上の区分）', SRC_R)
for r_, v_, msg in ((19, 250, '80 未満'), (20, 250, '80〜105'), (26, 250, '80〜105'), (21, 200, '105 以上'), (29, 200, '105 以上'), (30, 200, '150 以上')):
    c.fill('rsR', r_).fill('rsV', v_).num(f'{r_}/{v_} の RSBI', '#rsN', r_ / (v_ / 1000), 0).has(f'{r_}/{v_} の判定', '#rsNote', msg)
c = Case('rsbi', '境目：空欄・0', '呼吸数 空欄・換気量 350 → 呼吸数 0', '呼吸数か換気量が無いときは数を出さない', SRC_R)
c.fill('rsV', 350).eq('呼吸数 空欄', '#rsN', '－').fill('rsR', 0).eq('呼吸数 0', '#rsN', '－')

# =====================================================================
# 7. ROX index（rox）
# =====================================================================
SRC_X = 'ROX ＝（SpO₂ ÷ FiO₂）÷ 呼吸数。Roca ら, AJRCCM 2019：4.88 以上は成功しやすい。2 時間 2.85 未満・6 時間 3.47 未満・12 時間 3.85 未満は失敗のリスク'


def rox(s, f, r_): return (s / f) / r_


c = Case('rox', 'ふつうの値：SpO₂ 94・FiO₂ 0.5・呼吸数 28', 'SpO₂ 94、FiO₂ 0.5、呼吸数 28、12 時間以降。そのあと FiO₂ を 50（％）で入れる', 'ROX ＝（94 ÷ 0.5）÷ 28 ＝ 6.71', SRC_X)
c.fill('rxS', 94).fill('rxF', 0.5).fill('rxR', 28).num('ROX', '#rxN', rox(94, 0.5, 28), 2).has('判定', '#rxD', '4.88 以上')
c.fill('rxF', 50).num('FiO₂ を ％ で入れたときの ROX', '#rxN', rox(94, 0.5, 28), 2)
c = Case('rox', '境目：4.88 と、時間ごとの基準の両側', '4.88：95/0.6/32 と 33。12 時間：92/0.8/30 と 29。6 時間：90/0.8/33 と 32。2 時間：88/1.0/31 と 30',
         'ROX ＝ 4.95／4.80、3.83／3.97、3.41／3.52、2.84／2.93。基準より下は「リスクが高い」、基準以上で 4.88 未満は「中間域」', SRC_X)
c.fill('rxS', 95).fill('rxF', 0.6).fill('rxR', 32).num('95/0.6/32', '#rxN', rox(95, 0.6, 32), 2).has('4.88 以上の側', '#rxD', '4.88 以上')
c.fill('rxR', 33).num('95/0.6/33', '#rxN', rox(95, 0.6, 33), 2).has('4.88 未満の側', '#rxD', '中間域')
c.fill('rxS', 92).fill('rxF', 0.8).fill('rxR', 30).num('92/0.8/30', '#rxN', rox(92, 0.8, 30), 2).has('12 時間 3.85 未満', '#rxD', '12 時間の基準 3.85 未満')
c.fill('rxR', 29).has('12 時間 3.85 以上', '#rxD', '中間域')
c.sel('rxT', '6 時間').fill('rxS', 90).fill('rxR', 33).num('90/0.8/33', '#rxN', rox(90, 0.8, 33), 2).has('6 時間 3.47 未満', '#rxD', '6 時間の基準 3.47 未満')
c.fill('rxR', 32).has('6 時間 3.47 以上', '#rxD', '中間域')
c.sel('rxT', '2 時間').fill('rxS', 88).fill('rxF', 1.0).fill('rxR', 31).num('88/1.0/31', '#rxN', rox(88, 1.0, 31), 2).has('2 時間 2.85 未満', '#rxD', '2 時間の基準 2.85 未満')
c.fill('rxR', 30).has('2 時間 2.85 以上', '#rxD', '中間域')
c = Case('rox', '境目：空欄・範囲外の FiO₂', 'SpO₂ 94・呼吸数 28 で FiO₂ 空欄 → 0.2（0.21 未満）', '値がそろわない、FiO₂ が 0.21 未満のときは数を出さない', SRC_X)
c.fill('rxS', 94).fill('rxR', 28).eq('FiO₂ 空欄', '#rxN', '－').fill('rxF', 0.2).eq('FiO₂ 0.2', '#rxN', '－')

# =====================================================================
# 8. 予測体重と 1 回換気量（pbw）
# =====================================================================
SRC_P = '予測体重（ARDS Network, NEJM 2000）：男性 50 ＋ 0.91 ×（身長 cm − 152.4）、女性 45.5 ＋ 0.91 ×（身長 − 152.4）。1 回換気量 ＝ 予測体重 × mL/kg（6〜8、ARDS は 6 から）'


def pbw(h, sex): return (50 if sex == 'm' else 45.5) + 0.91 * (h - 152.4)


c = Case('pbw', 'ふつうの値：男性 170 cm', '身長 170 cm、男性', '予測体重 ＝ 50 ＋ 0.91 ×（170 − 152.4）＝ 66.0 kg。換気量 ＝ 66.0 × 4／6／8 ＝ 264／396／528 mL', SRC_P)
c.fill('pbH', 170).num('予測体重', '#pbN', pbw(170, 'm'), 1)
for k in (4, 5, 6, 7, 8):
    c.num(f'{k} mL/kg の換気量', '#pbTbl', pbw(170, 'm') * k, 0, row0=str(k), col=1)
c = Case('pbw', 'ふつうの値：女性 155 cm', '身長 155 cm、女性', '予測体重 ＝ 45.5 ＋ 0.91 ×（155 − 152.4）＝ 47.9 kg。6 mL/kg ＝ 287 mL、8 mL/kg ＝ 383 mL', SRC_P)
c.fill('pbH', 155).sel('pbS', '女性').num('予測体重', '#pbN', pbw(155, 'f'), 1)
c.num('6 mL/kg の換気量', '#pbTbl', pbw(155, 'f') * 6, 0, row0='6', col=1).num('8 mL/kg の換気量', '#pbTbl', pbw(155, 'f') * 8, 0, row0='8', col=1)
c = Case('pbw', '今の設定 VT と実体重：4・6・8 mL/kg の両側', '男性 170 cm、実体重 90 kg。設定 VT 450 → 540 → 380 → 250 mL',
         '設定 VT ÷ 予測体重 66.0 ＝ 6.8／8.2／5.8／3.8 mL/kg。8 超・6〜8・6 未満・4 未満で文が変わる。実体重との差 ＝ 90 − 66.0 ＝ ＋24.0 kg、実体重 × 8 ＝ 720 mL', SRC_P)
c.fill('pbH', 170).fill('pbW', 90)
c.num('実体重との差', '#pbSub', 90 - pbw(170, 'm'), 1, re_=r'より \+?(-?[\d.]+) kg').num('実体重で 8 mL/kg', '#pbTbl', 90 * 8, 0, re_=r'だと ([\d,]+) mL', row='実体重で')
c.has('実体重が予測体重の 1.2 倍を超える', '#pbTbl', '予測体重より大きく')
for v_, msg in ((450, '6〜8 mL/kg の範囲内'), (540, '8 mL/kg を超えています'), (380, '6 mL/kg 未満'), (250, '4 mL/kg 未満')):
    c.fill('pbV', v_).num(f'VT {v_} の mL/kg', '#pbChk', v_ / pbw(170, 'm'), 1, re_=r'＝ ([\d.]+) mL/kg').has(f'VT {v_} の文', '#pbChk', msg)
c = Case('pbw', '境目：低い身長・高い身長・空欄', '女性 140 cm → 男性 200 cm → 身長 空欄', '45.5 ＋ 0.91 ×（140 − 152.4）＝ 34.2 kg。50 ＋ 0.91 ×（200 − 152.4）＝ 93.3 kg。空欄は「－」', SRC_P)
c.sel('pbS', '女性').fill('pbH', 140).num('女性 140 cm', '#pbN', pbw(140, 'f'), 1)
c.sel('pbS', '男性').fill('pbH', 200).num('男性 200 cm', '#pbN', pbw(200, 'm'), 1)
c.fill('pbH', '').eq('身長 空欄', '#pbN', '－')

# =====================================================================
# 9. 栄養：必要エネルギー・蛋白・水分（nutrition）
# =====================================================================
SRC_N = ('予測体重は ARDS Network の式。BMI ＝ 体重 ÷ 身長(m)²。BMI 30 以上は調整体重 ＝ 予測体重 ＋ 0.4 ×（実体重 − 予測体重）（係数 0.4 は画面の説明の決まり）。'
         'エネルギー 20〜30 kcal/kg/日、急性期の初めは 25 kcal/kg の 70%（ESPEN ICU 2023 の考え方。画面の決まり）。蛋白 1.2〜2.0 g/kg、水分 25〜35 mL/kg。'
         'どれも「計算に使う体重」（BMI 30 以上は調整体重。画面に「調整体重で計算しています。実体重で計算すると過剰になります」と出る）で計算する。経腸栄養 mL ＝ 目標 kcal ÷ 濃度')


def nut(h, w, sex):
    p = pbw(h, sex); bmi = w / (h / 100) ** 2
    use = p + 0.4 * (w - p) if bmi >= 30 else w
    return p, bmi, use


def nut_checks(c, h, w, sex, acute, kc, hrs, water=(25, 30, 35)):
    # 水分も「計算に使う体重」で出す。理由：BMI 30 以上のとき、画面が「調整体重で計算しています。実体重で計算すると過剰になります」と言っているから
    p, bmi, use = nut(h, w, sex)
    tgt = use * 25 * (0.7 if acute else 1)
    c.num('予測体重', '#nuHead', p, 1, re_=r'予測体重 ([\d.]+) kg').num('BMI', '#nuHead', bmi, 1, re_=r'BMI ([\d.]+)')
    c.num('計算に使う体重', '#nuHead', use, 1, re_=r'計算に使う体重 ([\d.]+) kg').has('体重の種類', '#nuHead', '調整体重' if bmi >= 30 else '実体重')
    for k, row in ((20, '20 kcal/kg'), (25, '25 kcal/kg（目安）'), (30, '30 kcal/kg')):
        c.num(f'エネルギー {k} kcal/kg', '#nuTbl', use * k, 0, row=row, col=2)
    c.num('当面の目標 kcal', '#nuTbl', tgt, 0, row='当面の目標', col=2)
    for g, row in ((1.2, '1.2 g/kg'), (1.5, '1.5 g/kg（目安）'), (2.0, '2.0 g/kg')):
        c.num(f'蛋白 {g} g/kg', '#nuTbl', use * g, 0, row=row, col=2)
    for m, row in ((25, '25 mL/kg'), (30, '30 mL/kg（目安）'), (35, '35 mL/kg')):
        if m not in water: continue
        c.num(f'水分 {m} mL/kg', '#nuTbl', use * m, 0, row=row, col=2).num(f'水分 {m} mL/kg の mL/h', '#nuTbl', use * m / 24, 1, row=row, col=3)
    c.num('経腸栄養 mL/日', '#nuTbl', tgt / kc, 0, row='経腸栄養', col=2).num('経腸栄養 mL/h', '#nuTbl', tgt / kc / hrs, 1, re_=r'なら ([\d.]+) mL/h', row='経腸栄養', col=3)


c = Case('nutrition', 'ふつうの値：男性 165 cm・60 kg・急性期・1.0 kcal/mL・24 時間', '身長 165、男性、実体重 60 kg、急性期の初め、1.0 kcal/mL、24 時間',
         '予測体重 61.5、BMI 22.0 → 実体重 60 kg で計算。25 kcal/kg ＝ 1500、目標 ＝ 1500 × 0.7 ＝ 1050 kcal。蛋白 72／90／120 g。水分 1500／1800／2100 mL。経腸 1050 mL ÷ 24 ＝ 43.8 mL/h', SRC_N)
c.fill('nuH', 165).fill('nuW', 60)
nut_checks(c, 165, 60, 'm', True, 1.0, 24)
c = Case('nutrition', '肥満（調整体重）：男性 170 cm・100 kg・4 日目以降・1.5 kcal/mL・20 時間', '身長 170、男性、実体重 100 kg、4 日目以降、1.5 kcal/mL、20 時間',
         '予測体重 66.0、BMI 34.6 → 調整体重 ＝ 66.0 ＋ 0.4 ×（100 − 66.0）＝ 79.6 kg。25 kcal/kg ＝ 1990 kcal（4 日目以降はそのまま）。水分 30 mL/kg ＝ 79.6 × 30 ＝ 2388 mL（99.5 mL/h）。経腸 1990 ÷ 1.5 ＝ 1327 mL、÷ 20 ＝ 66.3 mL/h', SRC_N)
c.fill('nuH', 170).fill('nuW', 100).sel('nuP', '4 日目以降').sel('nuK', '1.5 kcal/mL').sel('nuT', '20 時間')
nut_checks(c, 170, 100, 'm', False, 1.5, 20, water=(30,))
c.has('BMI 30 以上の注意', '#nuNote', 'BMI 30 以上')
c = Case('nutrition', '境目：BMI 30 の両側と、BMI 18.5 未満', '男性 170 cm で 86 kg（BMI 29.8）→ 87 kg（BMI 30.1）。女性 160 cm・45 kg（BMI 17.6）・2.0 kcal/mL・16 時間',
         'BMI 30 未満は実体重（86 kg）、30 以上は調整体重（66.0 ＋ 0.4 × 21.0 ＝ 74.4 kg）。女性 160/45：25 × 45 × 0.7 ＝ 788 kcal、÷ 2.0 ＝ 394 mL、÷ 16 ＝ 24.6 mL/h', SRC_N)
c.fill('nuH', 170).fill('nuW', 86)
p, bmi, use = nut(170, 86, 'm'); c.num('86 kg の BMI', '#nuHead', bmi, 1, re_=r'BMI ([\d.]+)').num('86 kg で使う体重', '#nuHead', use, 1, re_=r'計算に使う体重 ([\d.]+) kg').has('86 kg の種類', '#nuHead', '実体重')
c.fill('nuW', 87)
p, bmi, use = nut(170, 87, 'm'); c.num('87 kg の BMI', '#nuHead', bmi, 1, re_=r'BMI ([\d.]+)').num('87 kg で使う体重', '#nuHead', use, 1, re_=r'計算に使う体重 ([\d.]+) kg').has('87 kg の種類', '#nuHead', '調整体重')
c.sel('nuS', '女性').fill('nuH', 160).fill('nuW', 45).sel('nuK', '2.0 kcal/mL').sel('nuT', '16 時間')
p, bmi, use = nut(160, 45, 'f'); tgt = use * 25 * 0.7
c.num('女性 160/45 の BMI', '#nuHead', bmi, 1, re_=r'BMI ([\d.]+)').num('目標 kcal', '#nuTbl', tgt, 0, row='当面の目標', col=2)
c.num('経腸 mL/日', '#nuTbl', tgt / 2.0, 0, row='経腸栄養', col=2).num('経腸 mL/h', '#nuTbl', tgt / 2.0 / 16, 1, re_=r'なら ([\d.]+) mL/h', row='経腸栄養', col=3)
c.has('BMI 18.5 未満の注意', '#nuNote', 'BMI 18.5 未満')
c.fill('nuW', '').has('実体重 空欄', '#nuHead', '身長・性別・実体重を入力')

# =====================================================================
# 10. ハリス・ベネディクト（harris）
# =====================================================================
SRC_H = ('Harris-Benedict の式（1919。日本の栄養の教科書に載る係数）：男性 66.47 ＋ 13.75W ＋ 5.0H − 6.76A、女性 655.1 ＋ 9.56W ＋ 1.85H − 4.68A。'
         '改訂版（Roza & Shizgal, 1984）：男性 88.362 ＋ 13.397W ＋ 4.799H − 5.677A、女性 447.593 ＋ 9.247W ＋ 3.098H − 4.330A。'
         '必要エネルギー ＝ BEE × 活動係数 × ストレス係数（Long の方法）。発熱 1℃ ごとに ＋0.13 は画面の決まり')


def bee(h, w, a, sex, rev=False):
    if rev: return 88.362 + 13.397 * w + 4.799 * h - 5.677 * a if sex == 'm' else 447.593 + 9.247 * w + 3.098 * h - 4.330 * a
    return 66.47 + 13.75 * w + 5.0 * h - 6.76 * a if sex == 'm' else 655.1 + 9.56 * w + 1.85 * h - 4.68 * a


c = Case('harris', 'ふつうの値：男性 165 cm・60 kg・70 歳・原法', '身長 165、体重 60、70 歳、男性、原法、活動 1.1、ストレス 1.0、発熱なし。そのあと改訂版に替える',
         'BEE ＝ 66.47 ＋ 13.75 × 60 ＋ 5.0 × 165 − 6.76 × 70 ＝ 1243 kcal。必要エネルギー ＝ 1243 × 1.1 × 1.0 ＝ 1368 kcal（22.8 kcal/kg）。70% ＝ 957。改訂版の BEE ＝ 1287', SRC_H)
c.fill('hbH', 165).fill('hbW', 60).fill('hbA', 70)
b = bee(165, 60, 70, 'm'); t = b * 1.1 * 1.0
c.num('BEE', '#hbBEE', b, 0).num('必要エネルギー', '#hbSub', t, 0, re_=r'＝ ([\d,]+) kcal/日').num('体重あたり', '#hbSub', t / 60, 1, re_=r'体重あたり ([\d.]+) kcal/kg')
c.num('急性期の目標（70%）', '#hbTbl', t * 0.7, 0, row='急性期の当面の目標', col=2).has('判定（20〜30 kcal/kg の中）', '#hbNote', '範囲内です')
c.sel('hbE', '改訂版').num('改訂版の BEE', '#hbBEE', bee(165, 60, 70, 'm', True), 0)
c = Case('harris', '女性・係数と発熱あり：155 cm・50 kg・80 歳', '身長 155、体重 50、80 歳、女性、原法 → 改訂版、活動 1.2、ストレス 1.3、発熱 38℃（＋0.13）',
         '原法 BEE ＝ 655.1 ＋ 9.56 × 50 ＋ 1.85 × 155 − 4.68 × 80 ＝ 1045。改訂版 ＝ 1044。必要エネルギー（改訂版）＝ 1044 × 1.2 ×（1.3 ＋ 0.13）＝ 1791 kcal（35.8 kcal/kg → 30 超）', SRC_H)
c.fill('hbH', 155).fill('hbW', 50).fill('hbA', 80).sel('hbS', '女性').num('原法の BEE', '#hbBEE', bee(155, 50, 80, 'f'), 0)
c.sel('hbE', '改訂版').sel('hbAF', '1.2').sel('hbSF', '1.3').sel('hbF', '38℃')
b = bee(155, 50, 80, 'f', True); t = b * 1.2 * (1.3 + 0.13)
c.num('改訂版の BEE', '#hbBEE', b, 0).num('必要エネルギー', '#hbSub', t, 0, re_=r'＝ ([\d,]+) kcal/日').num('体重あたり', '#hbSub', t / 50, 1, re_=r'体重あたり ([\d.]+) kcal/kg')
c.has('判定（30 kcal/kg 超）', '#hbNote', '30 kcal/kg を超えています')
c = Case('harris', '境目：大きい体・小さい体・空欄', '男性 180 cm・120 kg・85 歳・活動 1.0・ストレス 0.9 → 女性 145 cm・35 kg・90 歳 → 年齢 空欄',
         '男性：BEE ＝ 2042、× 1.0 × 0.9 ＝ 1838 kcal（15.3 kcal/kg → 18 未満）。女性 145/35/90：BEE ＝ 837。空欄は「－」', SRC_H)
c.fill('hbH', 180).fill('hbW', 120).fill('hbA', 85).sel('hbAF', '1.0').sel('hbSF', '0.9')
b = bee(180, 120, 85, 'm'); t = b * 1.0 * 0.9
c.num('BEE', '#hbBEE', b, 0).num('必要エネルギー', '#hbSub', t, 0, re_=r'＝ ([\d,]+) kcal/日').has('判定（18 kcal/kg 未満）', '#hbNote', '18 kcal/kg を下回っています')
c.sel('hbS', '女性').fill('hbH', 145).fill('hbW', 35).fill('hbA', 90).num('女性 145/35/90 の BEE', '#hbBEE', bee(145, 35, 90, 'f'), 0)
c.fill('hbA', '').eq('年齢 空欄', '#hbBEE', '－')

# =====================================================================
# 11. 不感蒸泄・代謝水（iwl）
# =====================================================================
SRC_I = ('不感蒸泄 15 mL/kg/日（皮膚 10 ＋ 呼気 5）、体温が 37℃ を 1℃ 超えるごとに 15% 増、代謝水 5 mL/kg/日（輸液の教科書の目安）。'
         '呼気の割合（人工鼻 50%・加温加湿 5%・ハイフロー 20%）、高温の環境 15% 増、発汗の量は画面の決まり')


def iwl(w, t=37.0, rf=1.0, sweat=0, env=0.0):
    base = (w * 10 + w * 5 * rf) * (1 + max(0, t - 37) * 0.15) * (1 + env)
    return base + sweat, base + sweat - w * 5


c = Case('iwl', 'ふつうの値：60 kg・37.0℃・自発呼吸', '体重 60 kg、体温 37.0℃、自発呼吸、発汗なし', '不感蒸泄 ＝ 15 × 60 ＝ 900 mL/日（37.5 mL/h）。代謝水 ＝ 5 × 60 ＝ 300。差引 600 mL/日', SRC_I)
c.fill('ivsW', 60).fill('ivsT', 37.0)
tot, net = iwl(60)
c.num('不感蒸泄', '#ivsN', tot, 0).num('1 時間あたり', '#ivsSub', tot / 24, 1, re_=r'1 時間あたり 約 ([\d.]+) mL').num('差引', '#ivsSub', net, 0, re_=r'見えない喪失 約 ([\d,]+) mL/日')
c.num('皮膚から', '#ivsTbl', 600, 0, row='皮膚から', col=2).num('呼気から', '#ivsTbl', 300, 0, row='呼気から', col=2).num('代謝水', '#ivsTbl', 300, 0, row='代謝水', col=2)
c = Case('iwl', '発熱：60 kg・38.5℃', '体重 60 kg、体温 38.5℃、自発呼吸', '900 ×（1 ＋ 1.5 × 0.15）＝ 1102.5 mL/日。発熱の分 ＋202.5。差引 802.5', SRC_I)
c.fill('ivsW', 60).fill('ivsT', 38.5)
tot, net = iwl(60, 38.5)
c.num('不感蒸泄', '#ivsN', tot, 0).num('発熱の分', '#ivsTbl', tot - 900, 0, row='発熱の分', col=2).num('差引', '#ivsSub', net, 0, re_=r'見えない喪失 約 ([\d,]+) mL/日')
c = Case('iwl', '人工呼吸・発汗・環境', '70 kg・39.0℃・人工呼吸（加温加湿器）・発汗 中等度（500）。次に 60 kg・37℃ で 人工鼻 → ハイフロー → 自発呼吸で室温 高め',
         '70 kg：（700 ＋ 350 × 0.05）× 1.30 ＋ 500 ＝ 1433、差引 1083。人工鼻：600 ＋ 150 ＝ 750。ハイフロー：600 ＋ 60 ＝ 660。室温 高め：900 × 1.15 ＝ 1035', SRC_I)
c.fill('ivsW', 70).fill('ivsT', 39.0).sel('ivsR', '加温加湿器').sel('ivsS', '中等度')
tot, net = iwl(70, 39.0, 0.05, 500)
c.num('70 kg の不感蒸泄＋発汗', '#ivsN', tot, 0).num('70 kg の差引', '#ivsSub', net, 0, re_=r'見えない喪失 約 ([\d,]+) mL/日')
c.fill('ivsW', 60).fill('ivsT', 37.0).sel('ivsS', 'なし').sel('ivsR', '人工鼻').num('人工鼻', '#ivsN', iwl(60, 37, 0.5)[0], 0)
c.sel('ivsR', 'ハイフロー').num('ハイフロー', '#ivsN', iwl(60, 37, 0.2)[0], 0)
c.sel('ivsR', '自発呼吸').sel('ivsE', '高め').num('室温 高め', '#ivsN', iwl(60, 37, 1.0, 0, 0.15)[0], 0)
c = Case('iwl', '境目：体温 空欄・37℃ 未満・小さい体重・体重 空欄', '60 kg で体温 空欄 → 36.0℃。体重 3 kg。体重 空欄',
         '体温が無い・37℃ 以下なら増やさない（900 mL）。3 kg は 45 mL。体重が無ければ「－」', SRC_I)
c.fill('ivsW', 60).num('体温 空欄', '#ivsN', 900, 0).fill('ivsT', 36.0).num('体温 36.0℃', '#ivsN', 900, 0)
c.fill('ivsW', 3).num('3 kg', '#ivsN', 45, 0).fill('ivsW', '').eq('体重 空欄', '#ivsN', '－')

# =====================================================================
# 12. 血液ガス：予測 PaCO2・代償（abg）
# =====================================================================
SRC_A = ('代謝性アシドーシス：予測 PaCO₂ ＝ 1.5 × HCO₃⁻ ＋ 8 ± 2（Winter の式）。代謝性アルカローシス：0.7 × HCO₃⁻ ＋ 21 ± 2。'
         '呼吸性アシドーシス：PaCO₂ 10 上昇ごとに HCO₃⁻ 急性 1・慢性 3.5 上昇、pH は 1 mmHg ごとに急性 0.008・慢性 0.003 低下。'
         '呼吸性アルカローシス：PaCO₂ 10 低下ごとに HCO₃⁻ 急性 2・慢性 5 低下（画面の説明の数字。MSD マニュアルは慢性 4〜5）。'
         'AG ＝ Na −（Cl ＋ HCO₃⁻）、Alb 1 g/dL 低下ごとに ＋2.5、補正 HCO₃⁻ ＝ HCO₃⁻ ＋（AG − 12）')
G = '#gRes'


def gas(c, ph, co2, hco):
    c.fill('gPH', ph).fill('gCO2', co2).fill('gHCO', hco); return c


c = Case('abg', '代謝性アシドーシス：適切な代償と AG', 'pH 7.28、PaCO₂ 32、HCO₃⁻ 16。次に Na 140・Cl 104。次に Alb 2.0',
         '予測 PaCO₂ ＝ 1.5 × 16 ＋ 8 ＝ 32（30〜34）→ 実測 32 は適切。AG ＝ 140 −（104 ＋ 16）＝ 20（上昇）。補正 HCO₃⁻ ＝ 16 ＋（20 − 12）＝ 24。Alb 2.0 なら AG ＝ 20 ＋ 2.5 × 2 ＝ 25、補正 HCO₃⁻ ＝ 29（26 超 → 代謝性アルカローシスも）', SRC_A)
gas(c, 7.28, 32, 16)
c.has('一次性', G, '一次性：代謝性アシドーシス').num('予測 PaCO₂', G, 1.5 * 16 + 8, 1, re_=r'予測 PaCO₂：([\d.]+)（')
c.num('予測の下', G, 1.5 * 16 + 8 - 2, 1, re_=r'予測 PaCO₂：[\d.]+（([\d.]+)〜').num('予測の上', G, 1.5 * 16 + 8 + 2, 1, re_=r'予測 PaCO₂：[\d.]+（[\d.]+〜([\d.]+)）')
c.has('代償の判定', G, '適切な呼吸性代償')
c.fill('gNa', 140).fill('gCl', 104).num('AG', G, 140 - (104 + 16), 1, re_=r'AG ＝ (-?[\d.]+)').has('AG 上昇', G, 'AG 上昇型の代謝性アシドーシスがある')
c.num('補正 HCO₃⁻', G, 16 + (20 - 12), 1, re_=r'補正 HCO₃⁻ ＝ (-?[\d.]+)').has('補正 HCO₃⁻ の判定（22〜26 の中）', G, 'ほかの代謝性の異常は目立たない')
c.fill('gAlb', 2.0).num('Alb 補正 AG', G, 20 + 2.5 * (4 - 2.0), 1, re_=r'Alb 補正 AG ＝ (-?[\d.]+)').num('補正 HCO₃⁻（Alb 補正後）', G, 16 + (25 - 12), 1, re_=r'補正 HCO₃⁻ ＝ (-?[\d.]+)')
c.has('補正 HCO₃⁻ の判定（26 超）', G, '代謝性アルカローシスも隠れている')
c = Case('abg', '境目：Winter の式 ±2 の両側（HCO₃⁻ 12）', 'HCO₃⁻ 12 で（pH／PaCO₂）7.26/28 → 7.24/29 → 7.32/24 → 7.34/23。次に AG 正常：7.30/30/14、Na 140、Cl 114',
         '予測 PaCO₂ ＝ 1.5 × 12 ＋ 8 ＝ 26（24〜28）。28 と 24 は適切、29 は高い（呼吸性アシドーシスの合併）、23 は低い（呼吸性アルカローシスの合併）。AG ＝ 140 −（114 ＋ 14）＝ 12（正常）', SRC_A)
gas(c, 7.26, 28, 12).has('PaCO₂ 28（上の境目）', G, '適切な呼吸性代償')
gas(c, 7.24, 29, 12).has('PaCO₂ 29', G, '予測より高い → 呼吸性アシドーシスの合併')
gas(c, 7.32, 24, 12).has('PaCO₂ 24（下の境目）', G, '適切な呼吸性代償')
gas(c, 7.34, 23, 12).has('PaCO₂ 23', G, '予測より低い → 呼吸性アルカローシスの合併')
gas(c, 7.30, 30, 14).fill('gNa', 140).fill('gCl', 114).num('AG', G, 140 - (114 + 14), 1, re_=r'AG ＝ (-?[\d.]+)').has('AG 正常', G, '（正常）')
c = Case('abg', '代謝性アルカローシス', '7.50/46/35 → 7.46/50/35 → 7.56/40/35', '予測 PaCO₂ ＝ 0.7 × 35 ＋ 21 ＝ 45.5（43.5〜47.5）。46 は適切、50 は高い、40 は低い', SRC_A)
gas(c, 7.50, 46, 35).has('一次性', G, '一次性：代謝性アルカローシス').num('予測 PaCO₂', G, 0.7 * 35 + 21, 1, re_=r'予測 PaCO₂：([\d.]+)（').has('PaCO₂ 46', G, '適切な呼吸性代償')
gas(c, 7.46, 50, 35).has('PaCO₂ 50', G, '予測より高い → 呼吸性アシドーシスの合併')
gas(c, 7.56, 40, 35).has('PaCO₂ 40', G, '予測より低い → 呼吸性アルカローシスの合併')
c = Case('abg', '呼吸性アシドーシス：急性と慢性', '7.24/60/26 → 7.34/60/31', 'PaCO₂ 60（＋20）：予測 HCO₃⁻ 急性 ＝ 24 ＋ 0.1 × 20 ＝ 26、慢性 ＝ 24 ＋ 0.35 × 20 ＝ 31。予測 pH 急性 ＝ 7.40 − 0.008 × 20 ＝ 7.24、慢性 ＝ 7.40 − 0.003 × 20 ＝ 7.34', SRC_A)
gas(c, 7.24, 60, 26).has('一次性', G, '一次性：呼吸性アシドーシス')
c.num('急性の予測 HCO₃⁻', G, 24 + 0.1 * 20, 1, re_=r'予測 HCO₃⁻：急性 ([\d.]+)').num('慢性の予測 HCO₃⁻', G, 24 + 0.35 * 20, 1, re_=r'呼吸性アシドーシスの予測 HCO₃⁻：急性 [\d.]+、慢性 ([\d.]+)')
c.num('急性の予測 pH', G, 7.40 - 0.008 * 20, 2, re_=r'予測 pH：急性 ([\d.]+)').num('慢性の予測 pH', G, 7.40 - 0.003 * 20, 2, re_=r'予測 pH：急性 [\d.]+、慢性 ([\d.]+)')
c.has('HCO₃⁻ 26 → 急性', G, '呼吸性アシドーシス（急性）')
gas(c, 7.34, 60, 31).has('HCO₃⁻ 31 → 慢性', G, '呼吸性アシドーシス（慢性）')
c = Case('abg', '呼吸性アルカローシス：急性と慢性', '7.50/25/21 → 7.46/25/17', 'PaCO₂ 25（−15）：予測 HCO₃⁻ 急性 ＝ 24 − 0.2 × 15 ＝ 21、慢性 ＝ 24 − 0.5 × 15 ＝ 16.5（画面の説明「10 低下ごとに慢性 5 低下」で計算）', SRC_A)
gas(c, 7.50, 25, 21).has('一次性', G, '一次性：呼吸性アルカローシス')
c.num('急性の予測 HCO₃⁻', G, 24 - 0.2 * 15, 1, re_=r'呼吸性アルカローシスの予測 HCO₃⁻：急性 ([\d.]+)')
c.num('慢性の予測 HCO₃⁻（10 低下ごとに 5）', G, 24 - 0.5 * 15, 1, re_=r'呼吸性アルカローシスの予測 HCO₃⁻：急性 [\d.]+、慢性 ([\d.]+)')
c.has('HCO₃⁻ 21 → 急性', G, '呼吸性アルカローシス（急性）')
gas(c, 7.46, 25, 17).has('HCO₃⁻ 17 → 慢性', G, '呼吸性アルカローシス（慢性）')
c = Case('abg', '境目：正常・空欄', '7.40/40/24 → HCO₃⁻ 空欄', '3 つとも基準内なら「正常範囲」。値がそろわなければ判定しない', SRC_A)
gas(c, 7.40, 40, 24).has('正常', G, '正常範囲').fill('gHCO', '').has('HCO₃⁻ 空欄', G, 'pH・PaCO₂・HCO₃⁻ を入力すると')

# =====================================================================
# 13. メイロンの補正量（meylon）
# =====================================================================
SRC_M = '必要量（mEq）＝ 不足塩基量（BE のマイナス分）× 0.2 × 体重（メイロンの添付文書の式）。メイロン 7% は 1 mL ＝ 0.833 mEq、8.4% は 1 mL ＝ 1 mEq。半量から投与'
c = Case('meylon', 'ふつうの値：BE −10・60 kg', 'BE −10、体重 60 kg、メイロン 7%。次に 8.4% 製剤', '必要 HCO₃⁻ ＝ 10 × 60 × 0.2 ＝ 120 mEq。7%：120 ÷ 0.833 ＝ 144 mL（半量 72）。8.4%：120 mL（半量 60）', SRC_M)
c.fill('beV', -10).fill('beW', 60)
c.num('7% の mL', '#beN', 120 / 0.833, 0).num('必要 mEq', '#beS', 120, 1, re_=r'必要 HCO₃⁻ ([\d.,]+) mEq').num('7% の半量', '#beS', 120 / 0.833 / 2, 0, re_=r'半量 ([\d.,]+) mL')
c.sel('beP', '8.4%').num('8.4% の mL', '#beN', 120 / 1, 0).num('8.4% の半量', '#beS', 60, 0, re_=r'半量 ([\d.,]+) mL')
c = Case('meylon', '境目：小数の BE・BE が 0 以上・体重 空欄', 'BE −5.5・45 kg・7% → BE 0 → BE ＋2 → BE −10 で体重 空欄',
         '5.5 × 45 × 0.2 ＝ 49.5 mEq、÷ 0.833 ＝ 59 mL。BE が 0 以上、体重が無いときは数を出さない', SRC_M)
c.fill('beV', -5.5).fill('beW', 45).num('必要 mEq', '#beS', 5.5 * 45 * 0.2, 1, re_=r'必要 HCO₃⁻ ([\d.,]+) mEq').num('7% の mL', '#beN', 5.5 * 45 * 0.2 / 0.833, 0)
c.fill('beV', 0).eq('BE 0', '#beN', '－').fill('beV', 2).eq('BE ＋2', '#beN', '－').has('BE ＋2 の文', '#beS', 'BE がマイナスのときに使う')
c.fill('beV', -10).fill('beW', '').eq('体重 空欄', '#beN', '－')

# =====================================================================
# 14. 電解質の補正（electrolyte）
# =====================================================================
SRC_E = ('補正 Ca（Payne）＝ 測定 Ca ＋（4 − Alb）（Alb 4 未満のとき。基準 8.5〜10.2）。高血糖時の補正 Na ＝ Na ＋ 1.6 ×（血糖 − 100）÷ 100（Katz）、係数 2.4（Hillier）。'
         '血漿浸透圧 ＝ 2 × Na ＋ 血糖 ÷ 18 ＋ BUN ÷ 2.8、浸透圧ギャップ ＝ 実測 − 計算（10 以上で異常）。K は pH 0.1 低下ごとに約 0.6 上昇')
ER = '#elRes'
c = Case('electrolyte', '補正 Ca：ふつうの値と境目', '（Ca／Alb）8.0/2.5 → 7.0/3.0 → 7.5/3.0 → 9.4/3.2 → 9.5/3.2 → 9.0/4.5',
         '補正 Ca ＝ 9.5（基準内）／8.0（低 Ca）／8.5（境目・基準内）／10.2（境目・基準内）／10.3（高 Ca）／Alb 4.5 は補正なしで 9.0', SRC_E)
for ca, alb, exp, msg, where in ((8.0, 2.5, 9.5, '基準内', ER), (7.0, 3.0, 8.0, '補正後も低 Ca', '#elNote'), (7.5, 3.0, 8.5, '基準内', ER),
                                 (9.4, 3.2, 10.2, '基準内', ER), (9.5, 3.2, 10.3, '補正後は高 Ca', '#elNote')):
    c.fill('elCa', ca).fill('elAlb', alb).num(f'Ca {ca}・Alb {alb} の補正 Ca', ER, ca + (4 - alb), 1, re_=r'補正 Ca ([\d.]+) mg/dL').has(f'Ca {ca}・Alb {alb} の判定', where, msg)
c.fill('elCa', 9.0).fill('elAlb', 4.5).num('Alb 4.5 は補正しない', ER, 9.0, 1, re_=r'補正 Ca ([\d.]+) mg/dL').has('補正しない文', ER, '補正はしません')
c = Case('electrolyte', '補正 Na と浸透圧', 'Na 130・血糖 600 → Na 125・血糖 300 → Na 140・血糖 90。次に Na 140・血糖 180・BUN 28・実測浸透圧 320 → 実測 309 → 実測 310',
         '補正 Na ＝ 130 ＋ 1.6 × 5 ＝ 138.0（係数 2.4 なら 142.0）。125 ＋ 1.6 × 2 ＝ 128.2（補正しても低 Na）。血糖 100 以下は補正不要。浸透圧 ＝ 280 ＋ 10 ＋ 10 ＝ 300、ギャップ ＝ 20／9／10（10 以上で注意）', SRC_E)
c.fill('elNa', 130).fill('elBs', 600).num('補正 Na（1.6）', ER, 130 + 1.6 * 5, 1, re_=r'補正 Na ([\d.]+) mEq/L').num('補正 Na（2.4）', ER, 130 + 2.4 * 5, 1, re_=r'／ ([\d.]+)（係数 2.4）')
c.fill('elNa', 125).fill('elBs', 300).num('Na 125・血糖 300', ER, 125 + 1.6 * 2, 1, re_=r'補正 Na ([\d.]+) mEq/L').has('補正しても低 Na', '#elNote', '補正しても低 Na')
c.fill('elNa', 140).fill('elBs', 90).has('血糖 100 以下', ER, 'Na の補正は不要')
c.fill('elBs', 180).fill('elBun', 28).fill('elOsm', 320)
osm = 2 * 140 + 180 / 18 + 28 / 2.8
c.num('計算浸透圧', ER, osm, 0, re_=r'計算浸透圧 ([\d,.]+) mOsm/kg').num('浸透圧ギャップ', ER, 320 - osm, 1, re_=r'浸透圧ギャップ (-?[\d.]+)').has('ギャップ 20 の注意', '#elNote', '浸透圧ギャップ 10 以上')
c.fill('elOsm', 309).num('実測 309 のギャップ', ER, 309 - osm, 1, re_=r'浸透圧ギャップ (-?[\d.]+)').hidden('ギャップ 9 は注意なし', '#elNote')
c.fill('elOsm', 310).has('ギャップ 10（境目）は注意あり', '#elNote', '浸透圧ギャップ 10 以上')
c = Case('electrolyte', 'pH で補正した K', '（K／pH）5.5/7.10 → 4.0/7.20 → 3.2/7.55 → 4.9/7.60', 'pH 7.40 のときの K ＝ K −（7.40 − pH）÷ 0.1 × 0.6 ＝ 3.7／2.8（低 K の注意）／4.1／6.1（高 K の注意）', SRC_E)
for k, ph, where, msg in ((5.5, 7.10, None, None), (4.0, 7.20, '#elNote', '補正すると低 K'), (3.2, 7.55, None, None), (4.9, 7.60, '#elNote', '補正すると高 K')):
    c.fill('elK', k).fill('elPh', ph).num(f'K {k}・pH {ph}', ER, k - (7.4 - ph) / 0.1 * 0.6, 1, re_=r'K ≒ ([\d.]+) mEq/L')
    if msg: c.has(f'K {k}・pH {ph} の注意', where, msg)
c.fill('elK', '').fill('elPh', '').has('全部 空欄', ER, '入れた項目だけ計算します')

# =====================================================================
# 15. BUN/Cr 比・FENa（buncr）
# =====================================================================
SRC_B = 'BUN/Cr 比 ＝ BUN ÷ Cr（20 超は腎前性、10〜20 は正常か腎性、10 未満は BUN が低い）。FENa ＝（尿 Na × 血清 Cr）÷（血清 Na × 尿 Cr）× 100（1% 未満は腎前性、2% 超は腎性）'
c = Case('buncr', 'BUN/Cr 比：ふつうの値と境目', '（BUN／Cr）40/1.2 → 20/1.0 → 21/1.0 → 30/1.5 → 10/1.0 → 9/1.0 → Cr 空欄',
         '33.3（20 超）／20.0（境目 → 10〜20）／21.0（20 超）／20.0 で Cr 1.5 以上の注意／10.0（境目 → 10〜20）／9.0（10 未満）', SRC_B)
for b_, cr, msg in ((40, 1.2, '20 超 → 腎前性のパターン'), (20, 1.0, '10〜20 → 正常範囲か腎性'), (21, 1.0, '20 超 → 腎前性のパターン'),
                    (30, 1.5, '10〜20 → 正常範囲か腎性'), (10, 1.0, '10〜20 → 正常範囲か腎性'), (9, 1.0, '10 未満 → BUN が低いパターン')):
    c.fill('bcB', b_).fill('bcC', cr).num(f'{b_}/{cr} の比', '#bcN', b_ / cr, 1).has(f'{b_}/{cr} の判定', '#bcNote', msg)
    if cr >= 1.5: c.has('Cr 1.5 以上の注意', '#bcNote', 'Cr 1.5 以上')
c.fill('bcC', '').eq('Cr 空欄', '#bcN', '－')
c = Case('buncr', 'FENa：ふつうの値と境目', '（尿 Na／血清 Na／尿 Cr／血清 Cr）15/140/80/1.5 → 60/135/30/2.0 → 28/140/20/1.0 → 56/140/20/1.0 → 尿 Cr 空欄',
         'FENa ＝ 0.20%（1% 未満）／2.96%（2% 超）／1.00%（境目 → 1〜2%）／2.00%（境目 → 1〜2%）', SRC_B)
for un, pn, uc, pc, msg in ((15, 140, 80, 1.5, '1% 未満：腎前性を示唆'), (60, 135, 30, 2.0, '2% 超：腎性（ATN）を示唆'),
                            (28, 140, 20, 1.0, '1〜2%：どちらもありうる'), (56, 140, 20, 1.0, '1〜2%：どちらもありうる')):
    c.fill('fUNa', un).fill('fPNa', pn).fill('fUCr', uc).fill('fPCr', pc)
    c.num(f'{un}/{pn}/{uc}/{pc} の FENa', '#fN', un * pc / (pn * uc) * 100, 2).has(f'{un}/{pn}/{uc}/{pc} の判定', '#fS', msg)
c.fill('fUCr', '').eq('尿 Cr 空欄', '#fN', '－')

# =====================================================================
# 16. 輸血：予測 Hb 上昇（transfusion）
# =====================================================================
HB_PER_UNIT = 28          # g。アプリの今の数字（26〜30 g の真ん中）。指針の例は 53 / 2。どちらにするかは作成者に相談中（2026-12-24）。元の説明：厚生労働省「血液製剤の使用指針」の例：2 単位（約 280 mL、Hb 19 g/dL）で約 53 g
SRC_T = ('厚生労働省「血液製剤の使用指針」：予測上昇 Hb 値（g/dL）＝ 投与 Hb 量（g）÷ 循環血液量（dL）。循環血液量（dL）＝ 体重 × 70 mL/kg ÷ 100。'
         '2 単位の Hb 量は約 53 g（1 単位 26.5 g）。例：50 kg に 2 単位で約 1.5 g/dL 上昇。必要単位数 ＝（目標 − 現在）× 循環血液量 ÷ 1 単位の Hb 量（切り上げ）')


def bv_dl(w): return 70 * w / 100
def hb_rise(w, u): return u * HB_PER_UNIT / bv_dl(w)
def units_need(w, hb, tgt): return math.ceil((tgt - hb) * bv_dl(w) / HB_PER_UNIT - 1e-9)


c = Case('transfusion', 'ふつうの値：指針の例（50 kg・2 単位）', '体重 50 kg、投与 2 単位', '循環血液量 ＝ 70 × 50 ÷ 100 ＝ 35 dL。上昇 ＝ 53 g ÷ 35 dL ＝ 1.51 g/dL', SRC_T)
c.fill('tW', 50).fill('tU', 2).num('予測 Hb 上昇', '#tN', hb_rise(50, 2), 1).num('循環血液量 dL', '#tS', bv_dl(50), 0, re_=r'循環血液量 ([\d.,]+) dL')
c = Case('transfusion', 'ふつうの値：55 kg・Hb 6.8 → 8・2 単位', '体重 55 kg、現在 Hb 6.8、目標 8、投与 2 単位', '循環血液量 38.5 dL。上昇 ＝ 53 ÷ 38.5 ＝ 1.38 g/dL。必要 ＝（8 − 6.8）× 38.5 ÷ 26.5 ＝ 1.74 → 2 単位', SRC_T)
c.fill('tW', 55).fill('tHb', 6.8).fill('tTgt', 8).fill('tU', 2)
c.num('予測 Hb 上昇', '#tN', hb_rise(55, 2), 1).num('循環血液量 dL', '#tS', bv_dl(55), 0, re_=r'循環血液量 ([\d.,]+) dL').num('必要単位数', '#tS', units_need(55, 6.8, 8), 0, re_=r'には約 ([\d.,]+) 単位', tol=0)
c = Case('transfusion', '境目：小さい体重で単位数が多い・大きい体重・空欄', '40 kg・Hb 5.0 → 8.0・4 単位 → 100 kg・2 単位 → 体重 空欄',
         '40 kg：循環血液量 28 dL、上昇 ＝ 106 ÷ 28 ＝ 3.79 g/dL、必要 ＝ 3.0 × 28 ÷ 26.5 ＝ 3.17 → 4 単位。100 kg：53 ÷ 70 ＝ 0.76 g/dL。空欄は「－」', SRC_T)
c.fill('tW', 40).fill('tHb', 5.0).fill('tTgt', 8.0).fill('tU', 4)
c.num('40 kg・4 単位の上昇', '#tN', hb_rise(40, 4), 1).num('40 kg の必要単位数', '#tS', units_need(40, 5.0, 8.0), 0, re_=r'には約 ([\d.,]+) 単位', tol=0)
c.fill('tW', 100).fill('tU', 2).num('100 kg・2 単位の上昇', '#tN', hb_rise(100, 2), 1)
c.fill('tW', '').eq('体重 空欄', '#tN', '－')

# =====================================================================
# 17. 血行動態（hemodynamics）
# =====================================================================
SRC_K = ('BSA（DuBois）＝ 0.007184 × 体重^0.425 × 身長^0.725。CI ＝ CO ÷ BSA。SV ＝ CO ÷ HR × 1000、SVI ＝ SV ÷ BSA。SVR ＝（MAP − CVP）÷ CO × 80、SVRI ＝ SVR × BSA。'
         'DO₂ ＝ CO × 1.34 × Hb × SaO₂ × 10、VO₂ ＝ CO × 1.34 × Hb ×（SaO₂ − SvO₂）× 10、O₂ER ＝ VO₂ ÷ DO₂')


def hemo(h, w, co, hr, map_, cvp, hb, sa, sv):
    bsa = 0.007184 * w ** 0.425 * h ** 0.725
    o = {'BSA': (bsa, 2), 'CI': (co / bsa, 2), 'SV': (co / hr * 1000, 0), 'SVI': (co / hr * 1000 / bsa, 0)}
    if cvp is not None:
        svr = (map_ - cvp) / co * 80; o['SVR'] = (svr, 0); o['SVRI'] = (svr * bsa, 0)
    do2 = co * 1.34 * hb * sa / 100 * 10; o['DO₂'] = (do2, 0); o['DO₂I'] = (do2 / bsa, 0)
    if sv is not None:
        vo2 = co * 1.34 * hb * (sa - sv) / 100 * 10; o['VO₂'] = (vo2, 0); o['O₂ER'] = (vo2 / do2 * 100, 0)
    return o


def hemo_case(c, h, w, co, hr, map_, cvp, hb, sa, sv, tag=''):
    for id_, v in (('hH', h), ('hW', w), ('hCO', co), ('hHR', hr), ('hMAP', map_), ('hCVP', cvp), ('hHb', hb), ('hSa', sa), ('hSv', sv)):
        c.fill(id_, '' if v is None else v)
    for k, (v, d) in hemo(h, w, co, hr, map_, cvp, hb, sa, sv).items():
        c.num(tag + k, '#hTbl', v, d, row0=k, col=1)


c = Case('hemodynamics', 'ふつうの値：160 cm・60 kg・CO 5', '身長 160、体重 60、CO 5、心拍 80、MAP 75、CVP 8、Hb 10、SaO₂ 97、SvO₂ 70',
         'BSA 1.62、CI ＝ 5 ÷ 1.62 ＝ 3.08、SV ＝ 62.5、SVR ＝（75 − 8）÷ 5 × 80 ＝ 1072、DO₂ ＝ 5 × 1.34 × 10 × 0.97 × 10 ＝ 650、VO₂ ＝ 181、O₂ER ＝ 28%', SRC_K)
hemo_case(c, 160, 60, 5, 80, 75, 8, 10, 97, 70)
c = Case('hemodynamics', '低心拍出の値：175 cm・80 kg・CO 3.2', '身長 175、体重 80、CO 3.2、心拍 110、MAP 60、CVP 12、Hb 8、SaO₂ 92、SvO₂ 55',
         'BSA 1.96、CI 1.63、SV 29、SVR ＝（60 − 12）÷ 3.2 × 80 ＝ 1200、DO₂ ＝ 3.2 × 1.34 × 8 × 0.92 × 10 ＝ 316、VO₂ ＝ 127、O₂ER ＝ 40%', SRC_K)
hemo_case(c, 175, 80, 3.2, 110, 60, 12, 8, 92, 55)
c = Case('hemodynamics', '境目：小さい体・大きい体・CVP 0・CVP 空欄', '140 cm・35 kg・CO 3・心拍 100・MAP 65・CVP 0・Hb 9・SaO₂ 95・SvO₂ 空欄 → 185 cm・120 kg・CO 8・心拍 90・MAP 90・CVP 空欄・Hb 14・SaO₂ 99・SvO₂ 75',
         '何も入れなければ計算しない。CVP 0 でも SVR ＝ 65 ÷ 3 × 80 ＝ 1733 を出す。CVP が空欄なら SVR は出さない。SvO₂ が空欄なら VO₂ は出さない', SRC_K)
c.has('何も入れていないとき', '#hTbl', '身長・体重・CO などを入力すると計算します')
hemo_case(c, 140, 35, 3, 100, 65, 0, 9, 95, None, '小さい体：')
c.nothas('SvO₂ 空欄なら VO₂ の行なし', '#hTbl', 'VO₂')
hemo_case(c, 185, 120, 8, 90, 90, None, 14, 99, 75, '大きい体：')
c.nothas('CVP 空欄なら SVR の行なし', '#hTbl', 'SVR')

# =====================================================================
# 18. 配合変化（compat）… 表なので、開く・2 剤を選ぶと判定が出る、だけ
# =====================================================================
SRC_C = '（計算なし）画面の表と説明文。判定の記号が出ることと、画面の説明に書いてある組（ハンプ × ピトレシン・オノアクト ＝ ×、ハンプ × ソルデム1 ＝ △、セフトリアキソン × Ca を含む輸液 ＝ ▲）だけ確かめる'
c = Case('compat', '一般の配合変化：2 剤を選ぶ', '薬剤 1 ノルアドレナリン。薬剤 2 なし → 炭酸水素 Na', '（計算なし）カテコラミンはアルカリ性の薬で失活する → 同じルートは避ける', SRC_C)
c.sel('cpA', 'ノルアドレナリン（ノルアドリナリン）').has('薬剤 1 だけ：避けるものの一覧', '#cpList', '避けるもの')
c.sel('cpB', '炭酸水素 Na').has('2 剤の判定', '#cpRes', '混ぜない・同じルートで流さない')
c = Case('compat', '当院の配合変化表（46 剤）：2 剤を選ぶ', '薬剤 1 ハンプ × 薬剤 2 ピトレシン → オノアクト → ソルデム1。薬剤 1 ノルアドレナリン × 薬剤 2 フェンタニル',
         '（計算なし）画面の説明：ハンプ × ピトレシン、ハンプ × オノアクトは ×。ハンプ × ソルデム1 は △。ほかの組は ○×△− のどれかが出る', SRC_C)
c.sel('cmA', 'ハンプ').sel('cmB', 'ピトレシン').has('ハンプ × ピトレシン', '#cmRes', '×').has('ハンプ × ピトレシンの文', '#cmRes', '配合不可')
c.sel('cmB', 'オノアクト').has('ハンプ × オノアクト', '#cmRes', '×')
c.sel('cmB', 'ソルデム1').has('ハンプ × ソルデム1', '#cmRes', '△')
c.sel('cmA', 'ノルアドレナリン').sel('cmB', 'フェンタニル').match('記号が出る', '#cmRes', '[○×△−]')
c = Case('compat', '当院の抗菌薬 × 輸液の表：2 つを選ぶ', '抗菌薬 セフトリアキソン × 輸液 ラクテック → 抗菌薬 セファゾリン × 輸液 ソルデム1',
         '（計算なし）画面の説明：セフトリアキソンは Ca を含む輸液（ラクテックなど）で ▲。セファゾリンは配合変化なし（○）', SRC_C)
# 薬の名前のうしろに商品名（例：セファゾリン（セファメジン））が付くので、名前と記号の間は何が入ってもよい形で比べる
c.sel('abxA', 'セフトリアキソン').sel('abxF', 'ラクテック').match('セフトリアキソン × ラクテック ＝ ▲', '#abxRes', 'セフトリアキソン' + PAIR + ' × ラクテック' + PAIR + '：▲')
c.sel('abxA', 'セファゾリン').sel('abxF', 'ソルデム1').match('セファゾリン × ソルデム1 ＝ ○', '#abxRes', 'セファゾリン' + PAIR + ' × ソルデム1' + PAIR + '：○')

# =====================================================================
# 19. 膠質浸透圧（cop）
# =====================================================================
SRC_CP = ('画面に書いてある式：膠質浸透圧 ＝ 総蛋白 × 4 − 0.8（mmHg）。20 以下・25 未満で文が変わる。アルブミン 1 g で水 約 17 mL・約 5 mmHg、血漿量 40 mL/kg（体重 70 kg と仮定）は画面の決まり。'
          'この式の出どころは確かめられなかった（報告.md）')
SRC_LP = 'Landis–Pappenheimer の式（1963）：COP ＝ 2.1 × TP ＋ 0.16 × TP² ＋ 0.009 × TP³（mmHg）。画面は「Landis‐Pappenheimer の近似」と書いている'


def cop_lin(tp): return tp * 4 - 0.8
def cop_lp(tp): return 2.1 * tp + 0.16 * tp ** 2 + 0.009 * tp ** 3


c = Case('cop', '画面の式どおりか：ふつうの値と境目', '総蛋白 7.0 → 6.0 → 6.45 → 5.2（アルブミン 2.4）→ 空欄',
         'TP × 4 − 0.8 ＝ 27.2（正常範囲）／23.2（やや低下）／25.0（境目 → 正常範囲）／20.0（境目 → 20 以下）。アルブミンの割合 ＝ 2.4 ÷ 5.2 ＝ 46%', SRC_CP)
for tp, msg in ((7.0, 'おおむね正常範囲'), (6.0, 'やや低下'), (6.45, 'おおむね正常範囲'), (5.2, '20 以下')):
    c.fill('cpTP', tp).num(f'TP {tp} の膠質浸透圧', '#cpN', cop_lin(tp), 1).has(f'TP {tp} の判定', '#cpNote', msg)
c.fill('cpAlb', 2.4).num('アルブミンの割合 %', '#cpS', 2.4 / 5.2 * 100, 0, re_=r'全体の約 ([\d.]+)%')
c.fill('cpTP', '').eq('総蛋白 空欄', '#cpN', '－')
c = Case('cop', 'アルブミン製剤で引ける水分', '25% 50 mL（12.5 g）× 1 本 → × 2 本 → 5% 250 mL × 1 本（体重は入れない ＝ 70 kg と仮定）',
         '12.5 g × 17 ＝ 213 mL。血漿量 ＝ 70 × 40 ÷ 100 ＝ 28 dL、Alb 上昇 ＝ 12.5 ÷ 28 ＝ 0.45 g/dL、膠質浸透圧 ＋2.2 mmHg（1 g/dL で 5）。2 本なら 25 g、425 mL、0.89 g/dL、＋4.5', SRC_CP)
for bot in (1, 2):
    g = 12.5 * bot
    c.fill('cpBot', bot).num(f'{bot} 本のアルブミン g', '#cpAlbBox', g, 1, re_='アルブミン' + PAIR + r' ([\d.]+) g').num(f'{bot} 本で引ける水分 mL', '#cpAlbBox', g * 17, 0, re_=r'約 ([\d,]+) mL')
    c.num(f'{bot} 本の Alb 上昇 g/dL', '#cpAlbBox', g / 28, 1, re_=r'約 ([\d.]+) g/dL').num(f'{bot} 本の膠質浸透圧の上昇', '#cpAlbBox', g / 28 * 5, 1, re_=r'約 ＋([\d.]+) mmHg')
c.fill('cpBot', 1).sel('cpPrep', '5% 250 mL').has('5% 製剤の注意', '#cpAlbBox', '等張')
# 原式（Landis–Pappenheimer）との比較の組は外した。画面の式（TP × 4 − 0.8）の出どころを作成者に相談中（2026-12-24）

# =====================================================================
# 20. 周術期の体液喪失（periop）
# =====================================================================
SRC_PO = ('維持輸液は 4-2-1 ルール（Holliday-Segar）：10 kg まで 4 mL/kg/h、次の 10 kg は 2、それ以上は 1。'
          '術前の欠損 ＝ 2 mL × 体重 × 絶食時間、術中の喪失 ＝ 手術の種類ごとの mL/kg/h × 時間（3 時間を超えた分は半分）、開腹中の不感蒸泄 1 mL/kg/h、出血 ＝ ガーゼ g × 1.5 ＋ 吸引量。これらは画面に書いてある古典的な外科輸液の目安（画面の決まり）')


def m421(w): return w * 4 if w <= 10 else (40 + (w - 10) * 2 if w <= 20 else 60 + (w - 20))


def periop(w, f, lo, hi, h, ab, g=0, s=0):
    fast = 2 * w * f
    eff = min(h, 3) + max(0, h - 3) * 0.5
    ins = w * h if ab else 0
    bleed = g * 1.5 + s
    return fast, lo * w * eff, hi * w * eff, ins, bleed, fast + lo * w * eff + ins + bleed, fast + hi * w * eff + ins + bleed


c = Case('periop', 'ふつうの値：60 kg・絶食 12 時間・上腹部の開腹 4 時間・出血あり', '体重 60、絶食 12 時間、開腹：上腹部（5〜15）、手術 4 時間、ガーゼ 200 g、吸引 300 mL',
         '維持 ＝ 40 ＋ 20 ＋ 40 ＝ 100 mL/h。欠損 ＝ 2 × 60 × 12 ＝ 1440。術中 ＝ 5〜15 × 60 ×（3 ＋ 1 × 0.5）＝ 1050〜3150。不感蒸泄 ＝ 60 × 4 ＝ 240。出血 ＝ 200 × 1.5 ＋ 300 ＝ 600。合計 3330〜5430 mL', SRC_PO)
c.fill('poW', 60).fill('poF', 12).fill('poH', 4).fill('poG', 200).fill('poS', 300)
fast, olo, ohi, ins, bleed, tlo, thi = periop(60, 12, 5, 15, 4, True, 200, 300)
c.num('合計の下', '#poN', tlo, 0, re_=r'^\s*([\d,]+)〜').num('合計の上', '#poN', thi, 0, re_=r'〜([\d,]+)\s*$')
c.num('維持輸液 mL/h', '#poTbl', m421(60), 0, row='維持輸液（4', col=2).num('維持輸液 mL/日', '#poTbl', m421(60) * 24, 0, re_=r'（([\d,]+) mL/日）', row='維持輸液（4', col=2)
c.num('術前の欠損', '#poTbl', fast, 0, row='術前の欠損', col=2)
c.num('術中の喪失の下', '#poTbl', olo, 0, re_=r'^\s*([\d,]+)〜', row='術中の体液喪失', col=2).num('術中の喪失の上', '#poTbl', ohi, 0, re_=r'〜([\d,]+) mL', row='術中の体液喪失', col=2)
c.num('開腹中の不感蒸泄', '#poTbl', ins, 0, row='開腹中の不感蒸泄', col=2).num('出血', '#poTbl', bleed, 0, row='出血', col=2)
c.num('手術中の維持輸液', '#poTbl', m421(60) * 4, 0, row='参考：手術中の維持輸液', col=2)
c = Case('periop', '開胸・3 時間ちょうど・出血なし', '体重 50、絶食 8 時間、開胸（3〜8）、手術 2 時間 → 開腹：下腹部（5〜10）、3 時間',
         '開胸 2 時間：欠損 800、術中 300〜800、不感蒸泄なし、合計 1100〜1600。下腹部 3 時間（半分にしない）：術中 750〜1500、不感蒸泄 150、合計 1700〜2450', SRC_PO)
c.fill('poW', 50).fill('poF', 8).sel('poT', '開胸').fill('poH', 2)
fast, olo, ohi, ins, bleed, tlo, thi = periop(50, 8, 3, 8, 2, False)
c.num('開胸：合計の下', '#poN', tlo, 0, re_=r'^\s*([\d,]+)〜').num('開胸：合計の上', '#poN', thi, 0, re_=r'〜([\d,]+)\s*$').nothas('開胸は不感蒸泄の行なし', '#poTbl', '開腹中の不感蒸泄')
c.sel('poT', '下腹部').fill('poH', 3)
fast, olo, ohi, ins, bleed, tlo, thi = periop(50, 8, 5, 10, 3, True)
c.num('下腹部 3 時間：合計の下', '#poN', tlo, 0, re_=r'^\s*([\d,]+)〜').num('下腹部 3 時間：合計の上', '#poN', thi, 0, re_=r'〜([\d,]+)\s*$')
c = Case('periop', '境目：4-2-1 ルールの区切りの体重・空欄', '体重 8 → 10 → 15 → 20 → 150 kg → 空欄', '維持 ＝ 32／40／50／60／190 mL/h。体重が無ければ「－」', SRC_PO)
for w in (8, 10, 15, 20, 150):
    c.fill('poW', w).num(f'{w} kg の維持輸液 mL/h', '#poTbl', m421(w), 0, row='維持輸液（4', col=2)
c.fill('poW', '').eq('体重 空欄', '#poN', '－')

# =====================================================================
# 21. 体液の見える化（fluid）
# =====================================================================
SRC_F = ('体液の区画：体重の 60%（男性）・50%（女性・高齢）が水、その 2/3 が細胞内・1/3 が細胞外、細胞外の 3/4 が間質・1/4 が血漿。循環血液量 70 mL/kg（生理学の教科書）。'
         '維持：水 25〜30 mL/kg/日、Na・K・Cl 各 1 mmol/kg/日（NICE CG174）。喪失の電解質 ＝ 液の組成（mEq/L）× 量（L）。組成の表（胃液 Na 60・K 10・Cl 130 など）は画面の表')
BC = '#bfComp'


def comp(w, f):
    tbw = w * f; ecf = tbw / 3
    return {'tbw': tbw, 'icf': tbw * 2 / 3, 'ecf': ecf, 'isf': ecf * 3 / 4, 'pl': ecf / 4, 'bv': w * 0.07}


def comp_checks(c, w, f, tag=''):
    k = comp(w, f)
    c.num(tag + '体内の水 L', BC, k['tbw'], 1, re_=r'体内の水 ([\d.]+) L').num(tag + '細胞内液 L', BC, k['icf'], 1, re_=r'細胞内液\s*([\d.]+) L')
    c.num(tag + '間質液 L', BC, k['isf'], 1, re_=r'間質液\s*([\d.]+) L').num(tag + '血漿 L', BC, k['pl'], 1, re_=r'血漿 ([\d.]+) L')
    c.num(tag + '細胞外液 L', BC, k['ecf'], 1, re_=r'細胞外液 ([\d.]+) L').num(tag + '循環血液量 L', BC, k['bv'], 1, re_=r'循環血液量 約\s*([\d.]+) L')
    c.num(tag + '細胞外液の 10% L', BC, k['ecf'] * 0.1, 1, re_=r'10%（([\d.]+) L）').num(tag + '細胞外液の 20% L', BC, k['ecf'] * 0.2, 1, re_=r'20%（([\d.]+) L）')


c = Case('fluid', 'ふつうの値：男性 60 kg の区画と 1 日の必要量', '体重 60 kg、男性（成人）',
         '水 ＝ 60 × 0.6 ＝ 36 L、細胞内 24、細胞外 12（間質 9、血漿 3）、循環血液量 4.2 L。維持：水 1500〜1800 mL（63〜75 mL/h）、Na・K・Cl 各 60 mEq、生食なら 60 ÷ 154 × 1000 ＝ 390 mL、KCL 20 mEq 製剤 3.0 本', SRC_F)
c.fill('bfW', 60)
comp_checks(c, 60, 0.6)
L = '#bfLoss'
c.num('水の下 mL', L, 60 * 25, 0, re_=r'^\s*([\d,]+)〜', row0='水', col=2).num('水の上 mL', L, 60 * 30, 0, re_=r'〜([\d,]+) mL（', row0='水', col=2)
c.num('水の下 mL/h', L, 60 * 25 / 24, 0, re_=r'（([\d.]+)〜', row0='水', col=2).num('水の上 mL/h', L, 60 * 30 / 24, 0, re_=r'〜([\d.]+) mL/h', row0='水', col=2)
c.num('Na mEq', L, 60, 0, re_=r'約 ([\d.]+) mEq', row0='Na', col=2).num('生食に直した量 mL', L, 60 / 154 * 1000, 0, re_='生食' + PAIR + r' ([\d,]+) mL', row0='Na', col=2)
c.num('K mEq', L, 60, 0, re_=r'約 ([\d.]+) mEq', row0='K', col=2).num('KCL 20 mEq 製剤の本数', L, 60 / 20, 1, re_=r'製剤 ([\d.]+) 本', row0='K', col=2)
c.num('Cl mEq', L, 60, 0, re_=r'約 ([\d.]+) mEq', row0='Cl', col=2)
c = Case('fluid', '喪失の評価：胃液 1000 mL・尿量 600 mL（男性 60 kg）', '体重 60 kg、男性、胃管・嘔吐 1000 mL、尿量 600 mL → 720 mL',
         '胃液 1 L：Na 60、K 10、Cl 130、HCO₃ 0 mEq。必要量と合わせて Na 120、K 70、Cl 190。細胞外液 12 L の 8%。尿量 600 ÷ 60 ÷ 24 ＝ 0.42 mL/kg/h（0.5 未満 → 乏尿）、720 mL は 0.50（乏尿と言わない）', SRC_F)
c.fill('bfW', 60).fill('bfL_g', 1000).fill('bfL_u', 600)
c.num('喪失の合計 mL', L, 1000, 0, re_=r'喪失の合計 ([\d,]+) mL').num('細胞外液に対する割合 %', L, 1000 / 1000 / 12 * 100, 0, re_=r'の約 ([\d.]+)%')
for i, (nm, lost, need) in enumerate((('Na', 60, 60), ('K', 10, 60), ('Cl', 130, 60)), start=1):
    c.num(f'失う {nm} mEq', L, lost, 0, row0='失う量 mEq/日', col=i).num(f'{nm} の合計の目安', L, lost + need, 0, row0='合計の目安', col=i)
c.num('失う HCO₃ mEq', L, 0, 0, row0='失う量 mEq/日', col=4).has('酸塩基の向き', L, '低 Cl 性代謝性アルカローシス')
c.num('尿量 mL/kg/h', L, 600 / 60 / 24, 2, re_=r'＝ ([\d.]+) mL/kg/h').has('尿量 0.42 は乏尿', L, '乏尿')
c.fill('bfL_u', 720).num('尿量 720 mL の mL/kg/h', L, 720 / 60 / 24, 2, re_=r'＝ ([\d.]+) mL/kg/h').nothas('尿量 0.50 は乏尿と言わない', L, '乏尿')
c = Case('fluid', '喪失の評価：小腸液 800 mL ＋ 下痢 600 mL（男性 60 kg）', '体重 60 kg、男性、膵液・小腸瘻・イレウス管 800 mL、下痢・回腸ストーマ 600 mL',
         '小腸液 0.8 L（Na 140・K 5・Cl 104・HCO₃ 30）＋ 下痢 0.6 L（Na 60・K 30・Cl 40・HCO₃ 30）＝ Na 148、K 22、Cl 107、HCO₃ 42 mEq → 代謝性アシドーシスの向き', SRC_F)
c.fill('bfW', 60).fill('bfL_s', 800).fill('bfL_d', 600)
for i, v in enumerate((140 * 0.8 + 60 * 0.6, 5 * 0.8 + 30 * 0.6, 104 * 0.8 + 40 * 0.6, 30 * 0.8 + 30 * 0.6), start=1):
    c.num(f'失う {("Na", "K", "Cl", "HCO₃")[i - 1]} mEq', L, v, 0, row0='失う量 mEq/日', col=i)
c.has('酸塩基の向き', L, '代謝性アシドーシス')
c = Case('fluid', '境目：小さい体重の女性の区画と、循環血液量のサイン', '体重 40 kg、女性（成人）。サイン 1 つ（収縮期血圧 100 未満）→ 2 つ（＋ 心拍数 90 超）',
         '水 ＝ 40 × 0.5 ＝ 20 L、細胞内 13.3、細胞外 6.7（間質 5.0、血漿 1.7）、循環血液量 2.8 L。サイン 2 つで蘇生輸液を考える。500 mL は細胞外液 6.7 L の 7.5%', SRC_F + '。サインと 500 mL のボーラスは NICE CG174')
c.fill('bfW', 40).sel('bfS', '女性')
comp_checks(c, 40, 0.5, '女性 40 kg：')
c.click('#bfSign [data-k="sbp"]', '収縮期血圧100未満').has('サイン 1 つ', '#bfAss', 'サインは 1 項目')
c.click('#bfSign [data-k="hr"]', '心拍数90超').has('サイン 2 つ', '#bfAss', '循環血液量の不足が疑われる（2 項目）')
c.num('500 mL が細胞外液に占める割合 %（女性 40 kg）', '#bfAss', 0.5 / comp(40, 0.5)['ecf'] * 100, 0, re_=r'細胞外液の約 ([\d.]+)%')
c.fill('bfW', '').has('体重 空欄', BC, '体重を入れると')

# =====================================================================
# 22. QTc（qtc）
# =====================================================================
SRC_Q = 'RR（秒）＝ 60 ÷ 心拍数。Bazett：QTc ＝ QT ÷ √RR。Fridericia：QTc ＝ QT ÷ ∛RR。440 ms 以上で延長、500 ms 以上で危険。心拍数 60 未満・90 超は Fridericia で判断（画面の決まり）'


def qtc(q, hr):
    rr = 60 / hr
    return q / math.sqrt(rr), q / rr ** (1 / 3)


def q_case(c, q, hr, msgs):
    b_, f_ = qtc(q, hr)
    c.fill('qtQ', q).fill('qtH', hr).num(f'QT {q}・心拍 {hr} の Bazett', '#qtN', b_, 0, re_=r'Bazett (\d+)').num(f'QT {q}・心拍 {hr} の Fridericia', '#qtN', f_, 0, re_=r'Fridericia (\d+)')
    for m in msgs: c.has(f'QT {q}・心拍 {hr} の判定', '#qtD', m)


c = Case('qtc', 'ふつうの値：QT 400・心拍数 80', 'QT 400 ms、心拍数 80', 'RR ＝ 0.75 秒。Bazett ＝ 400 ÷ √0.75 ＝ 462、Fridericia ＝ 400 ÷ ∛0.75 ＝ 440。心拍数 60〜90 なので Bazett で判断 → 延長', SRC_Q)
q_case(c, 400, 80, ('Bazett で判断', '延長（440 ms 以上）'))
c = Case('qtc', '境目：440 と 500 の両側（心拍数 60 ＝ RR 1 秒）', '心拍数 60 で QT 439 → 440 → 499 → 500', 'RR ＝ 1 秒なので QTc ＝ QT。439 は正常範囲、440 と 499 は延長、500 は「500 ms 以上」', SRC_Q)
q_case(c, 439, 60, ('正常範囲（440 ms 未満）',)); q_case(c, 440, 60, ('延長（440 ms 以上）',)); q_case(c, 499, 60, ('延長（440 ms 以上）',)); q_case(c, 500, 60, ('500 ms 以上',))
c = Case('qtc', '式の切り替え：心拍数 60 未満・90 超は Fridericia', '（QT／心拍数）360/100 → 480/50 → 380/90 → 380/91 → 440/59 → 空欄',
         '360/100：Bazett 465・Fridericia 427 → Fridericia で正常。480/50：438・452 → Fridericia で延長。380/90：465・435 → Bazett で延長。380/91：Fridericia 437 で正常。440/59：Fridericia 438 で正常', SRC_Q)
q_case(c, 360, 100, ('Fridericia で判断', '正常範囲')); q_case(c, 480, 50, ('Fridericia で判断', '延長（440 ms 以上）'))
q_case(c, 380, 90, ('Bazett で判断', '延長（440 ms 以上）')); q_case(c, 380, 91, ('Fridericia で判断', '正常範囲')); q_case(c, 440, 59, ('Fridericia で判断', '正常範囲'))
c.fill('qtQ', '').eq('QT 空欄', '#qtN', '－')

# =====================================================================
# スコア（合計の計算があるもの）
# =====================================================================
def score_case(name, inp, formula, src):
    key = {'GCS': 'gcs', 'CPOT': 'cpot', 'Child-Pugh': 'child', 'NIHSS': 'nihss', 'OHAT': 'ohat', 'NEWS2': 'news2'}[name.split('：')[0]]
    c = Case('score-' + key, name, inp, formula, src, open_='p=score'); return c


c = score_case('GCS：合計', 'E4 V5 M6 → E1 V1 M1 → E3 V4 M5', 'GCS ＝ E ＋ V ＋ M ＝ 15／3／12', 'Glasgow Coma Scale（Teasdale & Jennett, 1974）')
c.click('#scoreSeg button[data-s="gcs"]', 'GCS').opt('#s-gcs', 0, 4).eq('E だけ選んだとき', '#gcsN', '－')
for e, v, m in ((4, 5, 6), (1, 1, 1), (3, 4, 5)):
    c.opt('#s-gcs', 0, e).opt('#s-gcs', 1, v).opt('#s-gcs', 2, m).num(f'E{e} V{v} M{m} の合計', '#gcsN', e + v + m, 0, tol=0).has(f'E{e} V{v} M{m} の内訳', '#gcsD', f'E{e} V{v} M{m}')

c = score_case('CPOT：合計と 3 点の境目', '4 項目を 0,0,0,0 → 1,1,0,0 → 1,1,1,0 → 2,2,2,2', '合計 ＝ 0／2／3／8。3 点以上で痛みあり（2 点以下は痛みは少ない）', 'CPOT（Gélinas ら, 2006）。カットオフ 2 点超')
c.click('#scoreSeg button[data-s="cpot"]', 'CPOT')
for vals, msg in (((0, 0, 0, 0), '2 点以下'), ((1, 1, 0, 0), '2 点以下'), ((1, 1, 1, 0), '3 点以上：痛みあり'), ((2, 2, 2, 2), '3 点以上：痛みあり')):
    for i, v in enumerate(vals): c.opt('#s-cpot', i, v)
    c.num(f'{vals} の合計', '#cpotN', sum(vals), 0, tol=0).has(f'{vals} の判定', '#cpotD', msg)

c = score_case('Child-Pugh：合計と A・B・C の境目', '5 項目を 1,1,1,1,1 → 2,1,1,1,1 → 2,2,1,1,1 → 2,2,2,2,1 → 2,2,2,2,2 → 3,3,3,3,3', '合計 5・6 点は A、7〜9 点は B、10〜15 点は C', 'Child-Pugh 分類（Pugh ら, 1973）')
c.click('#scoreSeg button[data-s="child"]', 'Child')
for vals in ((1, 1, 1, 1, 1), (2, 1, 1, 1, 1), (2, 2, 1, 1, 1), (2, 2, 2, 2, 1), (2, 2, 2, 2, 2), (3, 3, 3, 3, 3)):
    for i, v in enumerate(vals): c.opt('#s-child', i, v)
    t = sum(vals); g = 'A' if t <= 6 else ('B' if t <= 9 else 'C')
    c.eq(f'{vals} の分類と点', '#chN', f'{g}（{t} 点）')

NI_MAX = (3, 2, 2, 2, 3, 3, 4, 4, 4, 4, 2, 2, 3, 2, 2)     # NIHSS 15 項目の最高点（合計 42）
c = score_case('NIHSS：合計と区分', '15 項目すべて 0 → 5a（左上肢）を 4 → 1a を 1 → すべて最高点', '合計 ＝ 0／4（軽症）／5（中等症）／42（重症）。1〜4 軽症、5〜15 中等症、16〜20 中等〜重症、21 以上 重症（画面の区分）', 'NIHSS（0〜42 点）。区分は画面の文')
c.click('#scoreSeg button[data-s="nihss"]', 'NIHSS')
for i in range(15): c.opt('#s-nihss', i, 0)
c.num('すべて 0 の合計', '#niN', 0, 0, tol=0).has('0 点の文', '#niD', '神経症状なし')
c.opt('#s-nihss', 6, 4).num('5a ＝ 4 の合計', '#niN', 4, 0, tol=0).has('4 点の区分', '#niD', '軽症')
c.opt('#s-nihss', 0, 1).num('＋ 1a ＝ 1 の合計', '#niN', 5, 0, tol=0).has('5 点の区分', '#niD', '中等症')
for i, v in enumerate(NI_MAX): c.opt('#s-nihss', i, v)
c.num('すべて最高点の合計', '#niN', sum(NI_MAX), 0, tol=0).has('42 点の区分', '#niD', '21 点以上：重症')

c = score_case('OHAT：合計と判定', '8 項目すべて 0 → 3 項目を 1 → すべて 1 → 1 項目だけ 2', '合計 ＝ 0／3／8／9。2 点の項目が 1 つでもあれば歯科の診察を検討（画面の決まり）', 'OHAT（Chalmers ら, 2005）。8 項目 × 0〜2 点')
c.click('#scoreSeg button[data-s="ohat"]', 'OHAT')
for i in range(8): c.opt('#s-ohat', i, 0)
c.num('すべて 0 の合計', '#ohN', 0, 0, tol=0).has('0 点の文', '#ohD', '大きな問題なし')
for i in range(3): c.opt('#s-ohat', i, 1)
c.num('3 項目が 1 の合計', '#ohN', 3, 0, tol=0)
for i in range(8): c.opt('#s-ohat', i, 1)
c.num('すべて 1 の合計', '#ohN', 8, 0, tol=0).nothas('2 点の項目なし', '#ohD', '歯科')
c.opt('#s-ohat', 0, 2).num('1 項目が 2 の合計', '#ohN', 9, 0, tol=0).has('2 点の項目あり', '#ohD', '2 点の項目が 1 つ → 歯科の診察を検討')

SRC_NW = ('NEWS2（英国王立内科医協会, 2017）の点数表：呼吸数 ≤8＝3、9〜11＝1、12〜20＝0、21〜24＝2、≥25＝3／SpO₂（スケール 1）≤91＝3、92〜93＝2、94〜95＝1、≥96＝0／酸素あり＝2／'
          '収縮期血圧 ≤90＝3、91〜100＝2、101〜110＝1、111〜219＝0、≥220＝3／脈拍 ≤40＝3、41〜50＝1、51〜90＝0、91〜110＝1、111〜130＝2、≥131＝3／意識 A＝0、CVPU＝3／'
          '体温 ≤35.0＝3、35.1〜36.0＝1、36.1〜38.0＝0、38.1〜39.0＝1、≥39.1＝2。合計 0〜4 低リスク（1 項目が 3 点なら報告）、5〜6 中リスク、7 以上 高リスク')


def n_rr(v): return 3 if v <= 8 else 1 if v <= 11 else 0 if v <= 20 else 2 if v <= 24 else 3
def n_sp1(v): return 3 if v <= 91 else 2 if v <= 93 else 1 if v <= 95 else 0
def n_sp2(v, o2):
    if v <= 83: return 3
    if v <= 85: return 2
    if v <= 87: return 1
    if v <= 92 or not o2: return 0
    return 1 if v <= 94 else 2 if v <= 96 else 3
def n_bp(v): return 3 if v <= 90 else 2 if v <= 100 else 1 if v <= 110 else 0 if v <= 219 else 3
def n_hr(v): return 3 if v <= 40 else 1 if v <= 50 else 0 if v <= 90 else 1 if v <= 110 else 2 if v <= 130 else 3
def n_bt(v): return 3 if v <= 35.0 else 1 if v <= 36.0 else 0 if v <= 38.0 else 1 if v <= 39.0 else 2


def news(c, rr, sp, o2, bp, hr, cvpu, bt, lv):
    c.fill('n2rr', rr).fill('n2sp', sp).fill('n2bp', bp).fill('n2hr', hr).fill('n2bt', bt)
    c.opt('#s-news2', 0, 2 if o2 else 0).opt('#s-news2', 1, 3 if cvpu else 0)
    t = n_rr(rr) + n_sp1(sp) + (2 if o2 else 0) + n_bp(bp) + n_hr(hr) + (3 if cvpu else 0) + n_bt(bt)
    c.num(f'呼吸数 {rr}・SpO₂ {sp}・酸素 {"あり" if o2 else "なし"}・血圧 {bp}・脈拍 {hr}・意識 {"CVPU" if cvpu else "A"}・体温 {bt} の合計', '#n2N', t, 0, tol=0).eq(f'合計 {t} 点の区分', '#n2D', lv)


c = score_case('NEWS2：合計と区分', '（呼吸数／SpO₂／酸素／血圧／脈拍／意識／体温）18/97/なし/120/75/A/36.8 → 22/93/あり/105/115/A/38.5 → 22/97/なし/120/115/A/36.8 → 22/94/なし/120/115/A/36.8 → 25/97/なし/120/75/A/36.8 → 22/97/なし/120/115/CVPU/36.8',
               '合計 ＝ 0（低）／10（高）／4（低）／5（中）／3 で 1 項目が 3 点／7（高）', SRC_NW)
c.click('#scoreSeg button[data-s="news2"]', 'NEWS2')
news(c, 18, 97, False, 120, 75, False, 36.8, '低リスク')
news(c, 22, 93, True, 105, 115, False, 38.5, '高リスク')
news(c, 22, 97, False, 120, 115, False, 36.8, '低リスク')
news(c, 22, 94, False, 120, 115, False, 36.8, '中リスク')
news(c, 25, 97, False, 120, 75, False, 36.8, '1 項目が 3 点')
news(c, 22, 97, False, 120, 115, True, 36.8, '高リスク')
c = score_case('NEWS2：点数表の境目（項目ごと）', '呼吸数 8・9・11・12・20・21・24・25／SpO₂ 91・92・93・94・95・96／血圧 90・91・100・101・110・111・219・220／脈拍 40・41・50・51・90・91・110・111・130・131／体温 35.0・35.1・36.0・36.1・38.0・38.1・39.0・39.1',
               '点数表の区切りの両側で、項目ごとの点が表どおりか（内訳の表示で確かめる）', SRC_NW)
c.click('#scoreSeg button[data-s="news2"]', 'NEWS2')
for id_, lab, fn, vals in (('n2rr', '呼吸数', n_rr, (8, 9, 11, 12, 20, 21, 24, 25)), ('n2sp', 'SpO₂', n_sp1, (91, 92, 93, 94, 95, 96)),
                           ('n2bp', '血圧', n_bp, (90, 91, 100, 101, 110, 111, 219, 220)), ('n2hr', '脈拍', n_hr, (40, 41, 50, 51, 90, 91, 110, 111, 130, 131)),
                           ('n2bt', '体温', n_bt, (35.0, 35.1, 36.0, 36.1, 38.0, 38.1, 39.0, 39.1))):
    for v in vals:
        c.fill(id_, v).num(f'{lab} {v} の点', '#n2det', fn(v), 0, re_=lab + r' (\d)', tol=0)
c = score_case('NEWS2：SpO₂ スケール 2（目標 88〜92% の人）', 'スケール 2 を選び、酸素ありで SpO₂ 83・85・87・90・93・95・97。酸素なしで 95',
               'スケール 2：≤83＝3、84〜85＝2、86〜87＝1、88〜92＝0、酸素ありで 93〜94＝1、95〜96＝2、≥97＝3。酸素なしの 93 以上は 0', SRC_NW)
c.click('#scoreSeg button[data-s="news2"]', 'NEWS2').opt('#s-news2', 2, 2).opt('#s-news2', 0, 2)
for v in (83, 85, 87, 90, 93, 95, 97):
    c.fill('n2sp', v).num(f'酸素あり SpO₂ {v} の点', '#n2det', n_sp2(v, True), 0, re_=r'SpO₂ (\d)', tol=0)
c.opt('#s-news2', 0, 0).fill('n2sp', 95).num('酸素なし SpO₂ 95 の点', '#n2det', n_sp2(95, False), 0, re_=r'SpO₂ (\d)', tol=0)


# =====================================================================
# 書き出し
# =====================================================================
def fmt_exp(ck):
    if ck['t'] == 'num':
        d = ck['d']; v = ck['exp']
        s = f"{v:.{min(d + 1, 4)}f}".rstrip('0').rstrip('.') if d < 3 else f"{v:.4f}".rstrip('0').rstrip('.')
        return f"{ck['label']} ≒ {s}" + ('（ぴったり）' if ck.get('tol') == 0 else '')
    if ck['t'] == 'has': return f"{ck['label']}：「{ck['exp']}」"
    if ck['t'] == 'not': return f"{ck['label']}：「{ck['exp']}」が出ない"
    if ck['t'] == 'eq': return f"{ck['label']}：「{ck['exp']}」"
    if ck['t'] == 'match': return f"{ck['label']}（画面の文にその形があるか）"
    if ck['t'] == 'hidden': return f"{ck['label']}"
    if ck['t'] == 'card': return f"{ck['label']}が開く"
    return ck['label']


TITLE = {'link': '0. 直接リンク（#c=ID）で開くか', 'gamma': '1. γ 計算（gamma）', 'dose': '2. 薬剤別の投与量の目安・γ 表（dose）', 'steroid': '3. ステロイドカバーと力価換算（steroid）',
         'pf': '4. P/F 比・A-aDO₂（pf）', 'rhythm': '5. 波形の見方（rhythm）', 'rsbi': '6. RSBI（rsbi）', 'rox': '7. ROX index（rox）', 'pbw': '8. 予測体重と 1 回換気量（pbw）',
         'nutrition': '9. 栄養：必要エネルギー・蛋白・水分（nutrition）', 'harris': '10. ハリス・ベネディクトの式（harris）', 'iwl': '11. 不感蒸泄・代謝水（iwl）',
         'abg': '12. 血液ガス：予測 PaCO₂・代償（abg）', 'meylon': '13. メイロンの補正量（meylon）', 'electrolyte': '14. 電解質の補正（electrolyte）', 'buncr': '15. BUN/Cr 比・FENa（buncr）',
         'transfusion': '16. 輸血：予測 Hb 上昇と必要単位数（transfusion）', 'hemodynamics': '17. 血行動態（hemodynamics）', 'compat': '18. 配合変化（compat）',
         'cop': '19. 膠質浸透圧（cop）', 'periop': '20. 周術期の体液喪失（periop）', 'fluid': '21. 体液の見える化（fluid）', 'qtc': '22. QTc（qtc）', 'score-gcs': 'スコア：GCS', 'score-cpot': 'スコア：CPOT', 'score-child': 'スコア：Child-Pugh', 'score-nihss': 'スコア：NIHSS',
         'score-ohat': 'スコア：OHAT', 'score-news2': 'スコア：NEWS2'}


def esc_md(s): return str(s).replace('|', '｜').replace('\n', ' ')


def write_md():
    out = ['# ICU ツール 計算テストの一覧（calc_cases.md）', '',
           '- このファイルは `calc_expect.py` が作る（手で直さない。直すときは `calc_expect.py` を直して `python3 calc_expect.py`）。',
           '- 期待した値は、右の列の式から計算した値（アプリを動かして出た値ではない）。当院の希釈・目安の範囲・画面の早見表と、画面に書いてある係数は「入れた値」として使った。',
           '- 数の比較は、アプリが表示する桁の最後の 1 桁で ±1 まで許す。「（ぴったり）」と書いた値（点数・単位数）は 1 違っても食い違いにする。',
           '- 「組」＝入れた値のまとまり。1 つの組の中で、値を替えながら何か所か比べる（下の「期待した値」に全部書いてある）。', '']
    n_case = len(CASES); n_ck = sum(1 for c in CASES for x in c.do if isinstance(x, dict))
    out += [f'合計：{n_case} 組、比べる値 {n_ck} 個。', '', '| 計算 | 組 | 比べる値 |', '|---|---|---|']
    order = []
    for c in CASES:
        if c.calc not in order: order.append(c.calc)
    for k in order:
        cs = [c for c in CASES if c.calc == k]
        out.append(f"| {TITLE[k]} | {len(cs)} | {sum(1 for c in cs for x in c.do if isinstance(x, dict))} |")
    out.append('')
    for k in order:
        out += [f'## {TITLE[k]}', '', '| 組 | 入れた値 | 期待した値 | 式 | 式の出どころ |', '|---|---|---|---|---|']
        if k == 'link':
            out.append('| 22 個の ID を 1 つずつ | `index.html#c=ID`（gamma、steroid、pf、rhythm、rsbi、dose、rox、pbw、nutrition、harris、iwl、abg、meylon、electrolyte、buncr、transfusion、hemodynamics、compat、cop、periop、fluid、qtc） | 計算タブに切り替わり、その ID のカードが開いて見えている | （計算なし） | 指示書の CALC_ID の一覧 |')
            out.append(''); continue
        for c in CASES:
            if c.calc != k: continue
            exps = '<br>'.join(esc_md(fmt_exp(x)) for x in c.do if isinstance(x, dict))
            out.append(f"| {esc_md(c.name)} | {esc_md(c.inp)} | {exps} | {esc_md(c.formula)} | {esc_md(c.src)} |")
        out.append('')
    out += ['## 式の出どころを、どこまで確かめたか', '',
            '1. 原文を今回ウェブで読んで確かめたもの（2 つ）',
            '   - 輸血：厚生労働省「血液製剤の使用指針」（予測上昇 Hb 値の式、循環血液量 70 mL/kg、2 単位で約 53 g、50 kg に 2 単位で約 1.5 g/dL）https://www.mhlw.go.jp/file/06-Seisakujouhou-11120000-Iyakushokuhinkyoku/0000065575.pdf',
            '   - 血液ガスの代償：MSD マニュアル プロフェッショナル版「酸塩基平衡障害」（Winter の式、呼吸性アルカローシスは PaCO₂ 10 低下ごとに HCO₃⁻ が急性 1〜2・慢性 4〜5 低下）https://www.msdmanuals.com/ja-jp/professional/10-内分泌疾患と代謝性疾患/酸塩基の調節と障害/酸塩基平衡障害',
            '2. 教科書的な式の名前を書いたが、原文は今回読んでいないもの：上の 2 つのほか全部（ARDS Network の予測体重、Bazett・Fridericia、ROX、RSBI、DuBois、Harris-Benedict、Payne、Katz・Hillier、4-2-1 ルール、NEWS2 の点数表、Coursin の量 など）。式そのものは広く使われる形で、数字はこのファイルの式の列に書いたとおり。',
            '3. 出どころを確かめられなかったもの：膠質浸透圧 ＝ 総蛋白 × 4 − 0.8（ウェブで探したが見つからなかった。報告.md の 3 番）。',
            '4. 「画面の決まり」と書いたもの：アプリの画面の説明に書いてある係数・区切り・当院の希釈。式の出どころではなく、入れた値として使った。', '']
    with open(os.path.join(HERE, 'calc_cases.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(out))
    return n_case, n_ck


def write_js():
    path = os.path.join(HERE, 'calc_t.js')
    src = open(path, encoding='utf-8').read()
    data = [{'calc': c.calc, 'name': c.name, 'open': c.open, 'do': c.do} for c in CASES]
    lines = ',\n'.join(json.dumps(x, ensure_ascii=False, separators=(',', ':')) for x in data)
    block = '/*CASES-BEGIN*/\nconst CASES=[\n' + lines + '\n];\n/*CASES-END*/'
    new, n = re.subn(r'/\*CASES-BEGIN\*/.*?/\*CASES-END\*/', lambda m: block, src, flags=re.S)
    if n != 1: raise SystemExit('calc_t.js に CASES の印が見つからない')
    open(path, 'w', encoding='utf-8').write(new)


if __name__ == '__main__':
    n_case, n_ck = write_md()
    write_js()
    print(f'{n_case} 組、比べる値 {n_ck} 個を calc_t.js と calc_cases.md に書いた')
