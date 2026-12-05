# ============================================================
# ##     ##    ###          ## #### ##     ## ######## ########  ##     ##
# ###   ###   ## ##         ##  ##  ###   ### ##       ##     ## ##     ##
# #### ####  ##   ##        ##  ##  #### #### ##       ##     ## ##     ##
# ## ### ## ##     ##       ##  ##  ## ### ## ######   ########  ##     ##
# ##     ## ######### ##    ##  ##  ##     ## ##       ##   ##   ##     ##
# ##     ## ##     ## ##    ##  ##  ##     ## ##       ##    ##  ##     ##
# ##     ## ##     ## ##    ##  ######  #### ##     ## ######## ##     ##  #######
#
#  Tool    : majimeru_render_expanded  v14
#  Author  : majimeru + とびうおぴょんぴょん
#  What    : レンダー設定 拡張版。かんたん設定→最終確認→レンダーの3段階で進む。
#  YouTube : https://www.youtube.com/@3DCGいろいろ
#  License : GPL-3.0 (free)
#            フリー配布です。自由に使ってください。
# ============================================================
# -*- coding: utf-8 -*-
"""
majimeru_render_expanded_v14.py
「レンダー設定 拡張版」ツール v14  by majimeru + とびうおぴょんぴょん

フリー配布版（GPL-3.0）。majimeru_render_simple v17 の全機能を引き継ぎ、
次の3つを足した拡張版です。

v1 で足したこと:
1. 段階で変わる画面（プログレッシブUI）
   - 画面は「1. 設定 → 2. 最終確認 → 3. レンダー」の3段階で切り替わる
   - 設定画面はまず「かんたん」だけ（画質・カメラ・大きさ・保存先）。
     「くわしく設定する」で v17 の全項目が出る
   - 最終確認は、レンダラー／カメラ／大きさ／フレーム／保存先／画質を
     1つずつ大きな文字で聞く（「カメラは ○○ でオッケー？」）
     「直す」を押すと設定画面（くわしい）に戻る
2. 画質プリセット（テスト／本番／超きれい）
   - Arnold は AA サンプル等を、他のレンダラーは解像度の％を自動で合わせる
3. 日本語／English の切替ボタン（窓の中でその場で全部切り替わる）

v2 で足したこと:
4. Maya のウィンドウにドッキングできる（端に組み込む／また浮かせる）
5. 起動直後はコンパクトな大きさにし、画面ごとに高さを変える
   （かんたん＝一番小さい／くわしい＝全項目／最終確認・完了＝中くらい）
   ※自動リサイズは浮いている時だけ。ドッキング中は Maya 側に従う
6. 「くわしい」画面をスクロール式にして、ドッキングで高さが
   足りなくても全部の項目に届くようにした

v3 で直したこと:
7. ドッキング方式を、実機 Maya で動いているスキニングツール
   （QDialog ベース＋MayaQWidgetDockableMixin）と全く同じ作りに統一。
   タイトルも生成直後に付ける（ドッキングのタブに出る）
8. 製品アイコン（とびうおの顔の高解像度版）を埋め込み、窓のアイコンと
   ヘッダーに使用。顔バリエーションも 1600px 静止画から 256px に
   縮小した高解像度版に差し替え、共作の印としてヘッダー右端に
   小さく（24px）残した
9. 中身が消えにくい堅牢化:
   - ウィンドウの参照をモジュール側で保持し続ける（開いた直後に
     参照が消えて中身ごと消える事故を防ぐ）
   - 全ウィジェットは自窓のレイアウト配下に完結させ、「くわしい」の
     ページは独立して組み立ててから QScrollArea に一度だけ入れる
   - 表示・画面切替・言語切替のたびに、今のページが見えていることを
     確認して、消えていたら表示し直す（_ensure_current_visible）

v4 で直したこと:
10. タイトルをロゴタイプ風に（極太900・16pt・字間広め・薄い影、
    太字フォントを優先して当てる）
11. 起動時に旧バージョンの窓も全部閉じる（v2 の空窓が一緒に
    出てしまう問題）
12. 大きさボタンの文字を短くして切れないようにした
    （1280×720 HD / 1920×1080 Full HD / 3840×2160 4K / 960×540）
13. 主アイコンを「スケートメットの顔＋白背景」に決定し差し替え
14. 窓（枠ごと）が勝手に消える問題への追加対策:
    - 参照の保持先を Maya 本体側に二重化した。QApplication と
      Maya メインウィンドウにも参照を持たせ、スクリプトエディタの
      exec でモジュールの名前空間が消えても窓が回収されない
    - WA_DeleteOnClose を切って、閉じても本体が消えないようにした
    - 起動時はアンカー済みの前インスタンスを確実に閉じて差し替える

v5 で直したこと:
15. 窓の内部名を v5 専用にした（objectName は
    MajimeruRenderExpandedV5Window、ドッキング用コントロール名も
    それに連なる v5 専用の名前）。v1〜v4 が全部同じ内部名を
    使っていたため、Maya に保存された旧バージョンのドッキング
    状態と衝突して、旧窓が復活したり新しい窓が消えたりした
    疑いがあるため。起動時の掃除（旧窓・旧コントロールを全部
    消してから開く）は今まで通り全バージョン分を行う

v6 で直したこと:
16. 大きさボタンを押した瞬間に Maya へ書き込むようにした
    （今までは「設定を反映」を押すまで何も変わらなかった）。
    書き込んだ後に読み戻して確認し、結果をステータスに正直に
    出す（変えられなかった・実際は違う大きさだった時はそう伝える）。
    選んだ大きさのボタンは光ったままになり、「かんたん」画面には
    今の大きさを大きな文字で出す。かんたん／くわしい両方の
    ボタンが連動する
    ※窓の内部名は v5 のまま（Maya のドッキング状態を引き継ぐ
      ため。表示上のバージョンだけ v6 に進めた）

v7 で足したこと:
17. 「かんたん」画面に抜けていた項目を全部足した:
    - フレーム（1枚だけ／範囲＋何コマ目から／何コマ目まで）
    - ファイル名（プレフィックス）
    - 名前の形（名前.拡張子／名前.番号.拡張子 の2択＋番号の桁数）
      ※くわしい側の name.#.ext チェックと桁数スピンと同期
    - 画像の形式（PNG / JPEG / EXR / TIFF / Targa）
    並びは 画質→カメラ→大きさ→フレーム→保存先→ファイル名→
    名前の形→形式。全部くわしい側と双方向に同期する（値は
    くわしい側が正本。collect_settings は従来通りそちらを読む）。
    最終確認の項目にもファイル名・名前の形・形式を足した
18. 最初に「何をレンダーする？」を大きく3択で聞くようにした
    （1枚だけ／アニメーション／複数ファイル連続）。選んだ
    モードで「かんたん」の中身が分岐する（1枚=フレーム範囲と
    名前の形を隠す／アニメーション=全部出す／複数ファイル=
    ファイル一覧を主役に大きく出す）。ファイル一覧は
    かんたん・くわしいで1つの実体を共有する。複数ファイルの
    説明には具体例（カット1、カット2…）を入れた。
    「くわしく設定する」ボタンは上の方（モード選択のすぐ下）へ
    移動した（「最終確認へ進む」は従来通り下）
19. 主アイコンを円形にした（白背景の顔を円く切り抜いた
    majimeru_tobiuo_icon_circle_v1.png。四隅は透明なので、
    ヘッダーでも窓アイコンでも円く見える）
20. ヘッダー右端の小さい顔アイコン（開くたびランダムの
    バリエーション表示）をやめた。主アイコンが顔の役割を
    果たすので不要と判断。埋め込みデータ（6種分）も外して
    ファイルを軽くした（約780KB→約245KB）
    ※窓の内部名は v5 のまま（表示上のバージョンだけ v7）

v8 で直したこと:
21. 「何をレンダーする？」と「くわしく設定する／かんたんに
    戻る」を、設定画面の常駐バー（段階表示のすぐ下）へ引っ越し
    した。かんたん・くわしいのどちらにいても、モード選択が
    いつでも触れて、くわしい設定への入口も消えない。
    モードのラジオは常駐バーに1組だけ作り、両画面で共有する
    （値は絶対に食い違わない）
22. 実機で崩れたレイアウトを直した:
    - 大きさ等のプリセットボタンに最小の高さ（36px）と
      縦方向 Fixed を与え、行が潰れて線状にならないようにした
    - 「かんたん」画面もスクロール式にした（画質メモがボタンに
      重なる・「今の大きさ」が縦に切れる事故の防止）
    - ドッキング時は workspaceControl のラベルも今のタイトルに
      同期する（タイトルバーが旧バージョン表示のまま残る対策）
23. セクション見出しを全部強くした: 太字・大きめ（14px）・
    左に琥珀色（#f5a623）の縦帯・上下の余白広め。
    「何をレンダーする？」は画面の主役の問いとして一段大きく
    （16px・帯も太く）した
    ※窓の内部名は v5 のまま（表示上のバージョンだけ v8）

v9 で直したこと:
24. フレーム範囲／ファイル名／名前の形／画像の形式が、変えても
    Maya に届いていなかった問題を直した:
    - 大きさ（v6）と同じく、変えた瞬間に Maya へ書き込むように
      した（書き込み後に読み戻して確認し、結果をステータスに
      正直に出す。変えられなかった時はそう伝える）
    - 書き込み処理は「設定を反映」と共通の部品（_write_frames /
      _write_prefix / _write_name_pattern / _write_format）に
      一本化した。同じ項目を書くコードは1か所だけにする
    - 名前の形は Maya 本体の手続き setMayaSoftwareFrameExt を
      使う（名前.番号.拡張子="3" は Render Settings の
      プルダウンが実際に呼ぶもの）。名前.拡張子 は従来まったく
      書いていなかった（"1" を書くようにした）。1枚モードでは
      手続きが animation を触るので呼ばず、桁数だけ書く
    - defaultRenderGlobals.extension は実在が確認できないので、
      ある時だけ書くようにした（無い環境でフレーム書き込み
      全体が失敗しないように）
    - かんたん⇔くわしいの同期は、変更シグナルでのその場の
      双方向同期を正とした（画面切替時のコピーは、信号が無い
      環境向けの保険として残した）
25. 全体に余裕を持たせた: プリセットボタンの最小高さを
    36→44px、主要ボタンはさらに大きく（最終確認へ進む 52px、
    レンダリング実行 48px）。ピルボタンの padding を
    6px 12px → 10px 18px にし、行間・ボタン間も 10〜12px に
    広げた。「かんたん」画面の目標の高さも 660→780 に上げ、
    足りない分はスクロールで吸収する
    ※窓の内部名は v5 のまま（表示上のバージョンだけ v9）

v10 で直したこと:
26. 画像の形式で JPEG と Targa が切り替わらなかった問題を直した:
    - 原因は Arnold 側（defaultArnoldDriver.aiTranslator）に書く
      文字列。拡張子そのままの "jpg" / "tga" を書いていたが、
      Arnold のドライバのトークンは拡張子とは別物だった
    - JPEG の正しいトークンは "jpeg"（Arnold 公式サポート
      Arnold Support Corner の setAttr 例と、パイプライン実装
      AYON の arnold_image_format_enum で確認）。"jpg" は
      登録されていない名前なので、文字列属性に書いてもエラーに
      ならず、ただ黙って効いていなかった
    - Targa は Arnold にドライバ自体が無い（Arnold for Maya
      公式ガイドの形式一覧は EXR / Deep EXR / JPEG / PNG /
      TIFF のみ）。書ける正しい値が存在しないので、嘘の値を
      書くのはやめ、Arnold 使用時に Targa を選んだら
      「Arnold では Targa は出せません」と、今実際に効いている
      形式の名前つきでステータスに正直に伝えるようにした
      （Maya 側の imageFormat=19 は従来通り書くので、
      Maya Software 等に切り替えれば Targa は使える）
    - PNG "png" / EXR "exr" / TIFF "tif" は正しかったので不変
    - defaultRenderGlobals.imageFormat の番号（PNG=32 /
      JPEG=8 / EXR=40 / TIFF=3 / Targa=19）は Autodesk 公式の
      renderGlobals ノード資料で確認し、全て正しかったので不変
    - ついでに、書き込み後は必ず読み戻して「実際に効いている
      形式」の名前で結果を伝えるようにした。読み戻しが意図と
      食い違っていたら、成功したふりをせず食い違いを伝える
27. 常駐バーの「くわしく設定する／かんたんに戻る」に色を付けた:
    今いる画面の方のボタンを、画質・大きさのボタンと同じ
    発光する選択色（緑）で光らせ、もう一方は通常色にする。
    画面を切り替えるたびにハイライトも入れ替わるので、
    今どっちの画面を使っているか一目で分かる
    ※窓の内部名は v5 のまま（表示上のバージョンだけ v10）

v11 で変えたこと:
28. 画像の形式から Targa を外した（選択肢は PNG / JPEG /
    OpenEXR / TIFF の4つだけ）。Arnold には Targa 出力が無い
    ので、選べても混乱するだけだったため
    - シーンの現在の形式が Targa のまま開いた時は、黙って
      別の形式に変えたりしない。プルダウンは未選択にし、
      最終確認などの「今の形式」の表示は Targa と正直に出す
      （別の形式を選べば、その場で切り替わる）
    ※窓の内部名は v5 のまま（表示上のバージョンだけ v11）

v12 で足したこと:
29. 「かんたん」画面に論理グラフの導線（下向き矢印）を入れた:
    セクションとセクションの間に琥珀色（#f5a623）の ▼ を置き、
    何をレンダーする？（常駐バー）→ 画質 → カメラ → 大きさ →
    フレーム範囲 → 保存先 → ファイル名 → 名前の形 →
    画像の形式 → 最終確認へ、と目が上から下へ流れるようにした。
    矢印は「下のセクション」の真上にくっつけて置き、その
    セクションがモードで隠れる時（フレーム範囲／名前の形／
    複数ファイル）は矢印も一緒に隠れる（矢印だけ浮く・
    二重になる事故の防止）。複数ファイル連続モードでは
    ファイル一覧が常駐バーのすぐ下に、矢印つきで主役として
    出る。「くわしい」画面は Maya 本来の並びのまま（矢印なし）
    ※窓の内部名は v5 のまま（表示上のバージョンだけ v12）

v13 で足したこと:
30. 「かんたん」画面にモーションブラーのセクションを足した
    （今までは「くわしい」画面にしか無かった）:
    - 導線の並びは フレーム範囲 → ▼ → モーションブラー → ▼ →
      保存先。止まっている絵を1枚出す時でも効く設定なので、
      モードによらず常に出す
    - ON / OFF のピルボタン（選んだ方が、画質ボタンと同じ
      選択色で光る）＋「長さ」スピン（0.0〜2.0、刻み 0.1。
      ON の時だけ触れる）
    - 変えた瞬間に Maya へ書く。即時反映と「設定を反映」は
      共通部品 _write_motion_blur を通り、書き込み後に
      読み戻して、結果をステータスに正直に出す
    - 書き込み先: Arnold は
      defaultArnoldRenderOptions.motion_blur_enable（0/1）と
      motion_blur_length（長さ。ON の時だけ書く。OFF の時に
      触ると、次に ON にした時の長さまで変わってしまうため）。
      Maya Software は defaultRenderGlobals.motionBlur
      （ON/OFF のみ）。それ以外のレンダラーは未対応と伝える
    - 最終確認にもモーションブラーの項目を足した
      （フレームの直後。ON の時は長さも聞く）
    ※窓の内部名は v5 のまま（表示上のバージョンだけ v13）

v14 で変えたこと:
31. フリー配布に切り替えた（GPL-3.0）。機能は v13 と同じ。
    ※窓の内部名は v5 のまま（表示上のバージョンだけ v14）

引き継いだ v17 のできること:
- レンダラー選択（シーンで使えるものだけ表示）
- レンダリングカメラの選択
- フレーム範囲（単一フレーム／範囲／By frame ステップ）
- 画像フォーマット（PNG / JPEG / EXR / TIFF）
- 解像度（数値入力＋プリセット 1280x720 / 1920x1080 / 3840x2160）
- 出力フォルダとファイル名プレフィックス
- フレームパディング（桁数）
- モーションブラー（Arnold の長さ指定つき）
- 複数シーンファイルの連続レンダリング
- 「設定を反映」: defaultRenderGlobals 等へ書き込み
- 「レンダリング実行」: 反映した上でレンダリング
    - 単一フレーム … cmds.render() でレンダービューに表示
    - 範囲 … cmds.RenderSequence() でシーケンスレンダリング（ファイル出力）

注意:
- Arnold の場合、画像フォーマットは defaultRenderGlobals.imageFormat では
  なく defaultArnoldDriver.aiTranslator で決まります。このツールは両方を
  設定します（ドライバノードが無い場合はスキップして案内文に残します）。
- 画像の形式の選択肢は PNG / JPEG / EXR / TIFF の4つです
  （Arnold には Targa 出力が無いので、v11 で Targa を外しました）。
  シーンが Targa のまま開いた時は、勝手に別の形式へ変えず、
  今の形式として Targa と表示します（プルダウンは未選択に
  なります。別の形式を選べば、その場で切り替わります）
- 出力フォルダはワークスペースの fileRule「images」に書き込みます
  （プロジェクトの画像出力先が変わります）。

起動方法:
    import majimeru_render_expanded_v14
    majimeru_render_expanded_v14.show_ui()

対応: Maya 2022 以降想定（PySide6 → PySide2 フォールバック）
"""

import base64
import os

import maya.cmds as cmds
import maya.mel as mel
from maya import OpenMayaUI as omui

try:
    from PySide6 import QtWidgets, QtCore, QtGui
    from shiboken6 import wrapInstance
except ImportError:  # Maya 2024 以前
    from PySide2 import QtWidgets, QtCore, QtGui
    from shiboken2 import wrapInstance

try:
    from maya.app.general.mayaMixin import MayaQWidgetDockableMixin
    DOCKABLE = True
except Exception:
    MayaQWidgetDockableMixin = object
    DOCKABLE = False


WINDOW_OBJECT_NAME = "MajimeruRenderExpandedV5Window"
WORKSPACE_CONTROL_NAME = WINDOW_OBJECT_NAME + "WorkspaceControl"

# 画面ごとの目標サイズ（幅, 高さ）。起動直後が縦に大きすぎたので、
# 段階に合わせて変える。使うのは浮いている時だけ（_fit_window 参照）。
STAGE_SIZES = {
    "easy": (520, 780),
    "detail": (580, 880),
    "check": (540, 540),
    "done": (540, 470),
}

# 選べる画像の形式と、defaultRenderGlobals.imageFormat の値
# （Maya 標準）。Autodesk 公式の renderGlobals ノード資料で
# 確認済み: Tiff=3 / JPEG=8 / PNG=32（OpenEXR=40 は現行 Maya
# の値、実機でも動作確認済み）。
# Targa（19）は v11 で選択肢から外した（Arnold に Targa 出力が
# 無く、選べても混乱するだけのため）。シーンが Targa の時に
# 「今の形式」を正直に表示するための対応表は、この下の
# FORMAT_LABEL_BY_CODE / FORMAT_EXT_BY_CODE にだけ残してある。
IMAGE_FORMATS = [
    (u"PNG", 32, "png"),
    (u"JPEG", 8, "jpg"),
    (u"OpenEXR", 40, "exr"),
    (u"TIFF", 3, "tif"),
]

# Arnold（defaultArnoldDriver.aiTranslator）に書く形式トークン。
# 拡張子とは別物（例: JPEG の拡張子は jpg だがトークンは "jpeg"）。
# 未登録の名前を文字列属性に書いてもエラーにはならず、黙って
# 効かないだけなので要注意。出典: Arnold 公式サポート
# （Arnold Support Corner の setAttr 例 "jpeg"）と、実績のある
# パイプライン実装 AYON（ayon-maya）の arnold_image_format_enum
# （jpeg / png / tif / exr）。
# "tga": None は、シーンが Targa のまま（v11 で選択肢からは
# 外した）設定を反映した時用。Arnold には Targa ドライバ自体が
# 無い（Arnold for Maya 公式ガイドの形式一覧は EXR / Deep EXR /
# JPEG / PNG / TIFF のみ）ので、嘘のトークンは書かず None
# （= Arnold 側には書かない。正直に「出せません」と伝える）。
ARNOLD_FORMAT_TRANSLATORS = {
    "png": "png",
    "jpg": "jpeg",
    "exr": "exr",
    "tif": "tif",
    "tga": None,
}


# 「今の形式」を表示するためだけの対応表（選べる形式は
# IMAGE_FORMATS だけ）。シーンが選択肢に無い形式（Targa 等）の
# 時も、番号から名前と拡張子を引いて正直に表示するために使う。
# ここに載っていても、プルダウンの選択肢にはならない。
FORMAT_LABEL_BY_CODE = {}
FORMAT_EXT_BY_CODE = {}
for _lbl, _cd, _ex in IMAGE_FORMATS:
    FORMAT_LABEL_BY_CODE[_cd] = _lbl
    FORMAT_EXT_BY_CODE[_cd] = _ex
FORMAT_LABEL_BY_CODE[19] = u"Targa"
FORMAT_EXT_BY_CODE[19] = "tga"


def _format_label_for_code(code):
    """imageFormat の番号から表示名を引く（無ければ None）"""
    if code is None:
        return None
    return FORMAT_LABEL_BY_CODE.get(code)


def _format_ext_for_code(code):
    """imageFormat の番号から拡張子を引く（無ければ None）"""
    if code is None:
        return None
    return FORMAT_EXT_BY_CODE.get(code)


def _format_label_for_translator(token):
    """Arnold トークンから表示名を引く（無ければ None）"""
    if not token:
        return None
    for label, _c, ext in IMAGE_FORMATS:
        if ARNOLD_FORMAT_TRANSLATORS.get(ext) == token:
            return label
    return None

# レンダラー候補: (currentRenderer の値, 表示名, 読み込み判定に使うプラグイン名 or None)
RENDERER_CANDIDATES = [
    ("mayaSoftware", u"Maya Software", None),
    ("mayaHardware2", u"Maya Hardware 2.0", None),
    ("arnold", u"Arnold", "mtoa"),
    ("vray", u"V-Ray", "vrayformaya"),
    ("redshift", u"Redshift", "redshift4maya"),
    ("renderman", u"RenderMan", "RenderMan_for_Maya"),
]

RESOLUTION_PRESETS = [
    (u"1280×720 HD", 1280, 720),
    (u"1920×1080 Full HD", 1920, 1080),
    (u"3840×2160 4K", 3840, 2160),
    (u"960×540", 960, 540),
]

# プリセットの (幅, 高さ) 一覧（選択中ハイライトの照合用）
RESOLUTION_DIMS = [(w, h) for _label, w, h in RESOLUTION_PRESETS]

# 画質プリセット: Arnold の defaultArnoldRenderOptions に書く値
ARNOLD_QUALITY = {
    "test": {
        "AASamples": 2, "GIDiffuseSamples": 1, "GIGlossySamples": 1,
        "GITransmissionSamples": 0, "GISssSamples": 0,
    },
    "normal": {
        "AASamples": 4, "GIDiffuseSamples": 2, "GIGlossySamples": 2,
        "GITransmissionSamples": 2, "GISssSamples": 2,
    },
    "super": {
        "AASamples": 6, "GIDiffuseSamples": 3, "GIGlossySamples": 3,
        "GITransmissionSamples": 3, "GISssSamples": 3,
    },
}

# 画質プリセット: Arnold 以外は defaultRenderGlobals.percentResolution を使う
PERCENT_QUALITY = {"test": 50.0, "normal": 100.0, "super": 100.0}

QUALITY_KEYS = ["test", "normal", "super"]


# ----------------------------------------------------------------------
# 日本語／English の文言辞書（窓の中の文字は全部ここから出す）
# ----------------------------------------------------------------------
STRINGS = {
    "jp": {
        "title": u"レンダー設定 拡張版 v14",
        "subtitle": u"カメラ・大きさ・フレーム・保存先を、1つずつ確認してから回します",
        "lang_btn": u"日本語 / English",
        "step1": u"1. 設定",
        "step2": u"2. 最終確認",
        "step3": u"3. レンダー",
        "quality_title": u"画質（速さと きれいさ）",
        "q_test": u"テスト（速い）",
        "q_normal": u"本番（きれい）",
        "q_super": u"超きれい",
        "q_note_none": u"押すと、速さと きれいさのバランスを自動で合わせます。",
        "q_note_test": u"速いけど少しザラつくかも。動きや構図の確認用。",
        "q_note_normal": u"きれいさと速さのバランスが良い、いつもの本番用。",
        "q_note_super": u"一番きれい。そのぶん時間がかかる。最終の仕上げ用。",
        "q_applied": u"画質を「{0}」に合わせました。",
        "camera": u"カメラ",
        "refresh": u"更新",
        "renderable_suffix": u"（レンダリング可能）",
        "size_title": u"大きさ",
        "size_current": u"今の大きさ：{0} × {1}",
        "size_applied": u"大きさを {0} × {1} に変えたよ",
        "size_mismatch": u"書き込んだけど、実際の大きさは {0} × {1} だったよ",
        "size_failed": u"大きさを変えられなかった（Render Settings 側で固定されているかも）",
        "frames_applied_range": u"フレームを {0} 〜 {1} に変えたよ",
        "frames_applied_single": u"フレームは今のコマ（{0}）だけにしたよ",
        "frames_failed": u"フレーム範囲を変えられなかった",
        "prefix_applied": u"ファイル名を「{0}」にしたよ",
        "prefix_failed": u"ファイル名を変えられなかった",
        "pattern_applied_number": u"名前の形を「名前.番号.拡張子」（{0}桁）に変えたよ",
        "pattern_applied_plain": u"名前の形を「名前.拡張子」に変えたよ",
        "pattern_failed": u"名前の形を変えられなかった",
        "format_applied": u"画像の形式を {0} に変えたよ",
        "format_failed": u"画像の形式を変えられなかった",
        "format_driver_failed": u"Arnold ドライバ形式は変えられなかった",
        "format_mismatch": u"画像の形式を {0} にできなかった（実際は {1} のまま）",
        "format_arnold_unsupported": u"Arnold では {0} は出せません（Arnold の形式は {1} のままです）",
        "folder_title": u"保存先",
        "browse": u"参照...",
        "to_detail_btn": u"くわしく設定する",
        "to_check_btn": u"最終確認へ進む",
        "back_easy_btn": u"かんたんに戻る",
        "render_btn": u"レンダリング実行",
        "renderer": u"レンダラー",
        "frame_title": u"フレーム範囲",
        "single": u"単一",
        "range": u"範囲",
        "start": u"開始:",
        "end": u"終了:",
        "by": u"By:",
        "easy_single": u"1枚だけ",
        "easy_start": u"何コマ目から",
        "easy_end": u"何コマ目まで",
        "prefix_title": u"ファイル名",
        "pattern_title": u"名前の形",
        "pat_plain": u"名前.拡張子",
        "pat_number": u"名前.番号.拡張子",
        "easy_padding": u"番号の桁数:",
        "format_title": u"画像の形式",
        "mode_q": u"何をレンダーする？",
        "top_single": u"1枚だけ",
        "top_range": u"アニメーション",
        "top_multi": u"複数ファイル連続",
        "multi_easy_note": u"場面ごとに分かれたファイル（カット1、カット2…）を並べて、順番にレンダーします",
        "image_title": u"画像",
        "format": u"形式:",
        "padding": u"パディング桁:",
        "filename": u"ファイル名:",
        "nameext": u"name.#.ext にする（推奨）",
        "mb_title": u"モーションブラー",
        "mb_enable": u"有効にする",
        "mb_length": u"長さ:",
        "mb_on": u"ON",
        "mb_off": u"OFF",
        "mb_applied_on": u"モーションブラーを ON にしたよ（長さ {0}）",
        "mb_applied_off": u"モーションブラーを OFF にしたよ",
        "mb_applied_software": u"モーションブラーを {0} にしたよ（Software は ON/OFF だけ）",
        "mb_failed": u"モーションブラーを変えられなかった",
        "mb_unsupported": u"モーションブラー: このレンダラーでは自動設定できません（Render Settings で手動で設定してください）",
        "check_q_mb_on": u"モーションブラーは\nON（長さ {0}）\nでオッケー？",
        "check_q_mb_off": u"モーションブラーは\nOFF\nでオッケー？",
        "mb_arnold_only": u"（Arnoldのみ）",
        "res_title": u"解像度",
        "width": u"幅:",
        "height": u"高さ:",
        "dpi": u"dpi:",
        "output_title": u"出力",
        "folder_label": u"保存先:",
        "prefix_label": u"プレフィックス:",
        "prefix_placeholder": u"例: shot01_beauty（空欄でも可）",
        "multi_title": u"複数ファイル連続レンダリング",
        "multi_note": u"場面ごとに分かれたファイル（カット1、カット2…）を並べて、順番にレンダーします。"
                      u"今のシーンは閉じるので先に保存を。"
                      u"単一の時は「開始」のフレームを描画。プレフィックスにはファイル名が付きます。"
                      u"保存先の中にシーンファイル名のフォルダを作って分けて保存します。",
        "add_file": u"ファイルを追加",
        "remove_file": u"選択を削除",
        "clear_files": u"全部消す",
        "multi_render_btn": u"連続レンダリング実行",
        "apply_btn": u"設定を反映",
        "status_default": u"「設定を反映」で Render Settings に書き込みます。\n"
                          u"「レンダリング実行」は、反映した上でそのままレンダリングします。",
        "folder_dialog": u"保存先フォルダを選ぶ",
        "check_q_renderer": u"レンダラーは\n{0}\nでオッケー？",
        "check_q_camera": u"カメラは\n{0}\nでオッケー？",
        "check_q_size": u"大きさは\n{0} × {1}\nでオッケー？",
        "check_q_frames_single": u"フレームは\n今のフレーム（{0}）だけ\nでオッケー？",
        "check_q_frames_range": u"フレームは\n{0} 〜 {1}（{2} フレームおき）\nでオッケー？",
        "check_q_folder": u"保存先は\n{0}\nでオッケー？",
        "check_q_folder_default": u"プロジェクトの images フォルダ",
        "check_q_prefix": u"ファイル名は\n{0}\nでオッケー？",
        "check_q_prefix_default": u"シーンの名前（自動）",
        "check_q_pattern": u"名前の形は\n{0}\nでオッケー？",
        "pattern_number_desc": u"名前.番号.拡張子（{0}桁）",
        "pattern_plain_desc": u"名前.拡張子",
        "check_q_format": u"画像の形式は\n{0}\nでオッケー？",
        "check_q_quality": u"画質は\n{0}\nでオッケー？",
        "check_q_quality_none": u"今のシーンの設定のまま",
        "check_q_files": u"ファイルは\n{0} 個まとめて連続レンダリング\nでオッケー？",
        "ok_btn": u"オッケー",
        "fix_btn": u"直す",
        "summary_title": u"全部オッケー！ まとめ",
        "start_btn": u"レンダリング開始",
        "done_title": u"レンダーが終わりました",
        "back_settings_btn": u"設定に戻る",
    },
    "en": {
        "title": u"Render Settings Expanded v14",
        "subtitle": u"Check the camera, size, frames and save folder - one by one - then render",
        "lang_btn": u"日本語 / English",
        "step1": u"1. Settings",
        "step2": u"2. Final Check",
        "step3": u"3. Render",
        "quality_title": u"Quality (speed vs. beauty)",
        "q_test": u"Test (fast)",
        "q_normal": u"Final (clean)",
        "q_super": u"Super clean",
        "q_note_none": u"Press one to set the speed / quality balance for you.",
        "q_note_test": u"Fast, but may look a bit grainy. For checking motion and framing.",
        "q_note_normal": u"Good balance of clean and fast. The everyday final setting.",
        "q_note_super": u"The cleanest picture, but takes the longest. For the final polish.",
        "q_applied": u"Quality set to \"{0}\".",
        "camera": u"Camera",
        "refresh": u"Refresh",
        "renderable_suffix": u" (renderable)",
        "size_title": u"Size",
        "size_current": u"Current size: {0} × {1}",
        "size_applied": u"Size changed to {0} × {1}.",
        "size_mismatch": u"Wrote it, but the actual size is {0} × {1}.",
        "size_failed": u"Could not change the size (it may be locked in Render Settings).",
        "frames_applied_range": u"Frames changed to {0} to {1}.",
        "frames_applied_single": u"Frames set to the current frame only ({0}).",
        "frames_failed": u"Could not change the frame range.",
        "prefix_applied": u"File name set to \"{0}\".",
        "prefix_failed": u"Could not change the file name.",
        "pattern_applied_number": u"Name pattern changed to name.#.ext ({0} digits).",
        "pattern_applied_plain": u"Name pattern changed to name.ext.",
        "pattern_failed": u"Could not change the name pattern.",
        "format_applied": u"Image format changed to {0}.",
        "format_failed": u"Could not change the image format.",
        "format_driver_failed": u"Could not change the Arnold driver format.",
        "format_mismatch": u"Could not set the format to {0} (it is still {1}).",
        "format_arnold_unsupported": u"Arnold cannot output {0} (Arnold's format stays {1}).",

        "folder_title": u"Save to",
        "browse": u"Browse...",
        "to_detail_btn": u"Show all settings",
        "to_check_btn": u"Go to final check",
        "back_easy_btn": u"Back to simple",
        "render_btn": u"Render Now",
        "renderer": u"Renderer",
        "frame_title": u"Frames",
        "single": u"Single",
        "range": u"Range",
        "start": u"Start:",
        "end": u"End:",
        "by": u"By:",
        "easy_single": u"Just 1 frame",
        "easy_start": u"From frame:",
        "easy_end": u"To frame:",
        "prefix_title": u"File name",
        "pattern_title": u"Name pattern",
        "pat_plain": u"name.ext",
        "pat_number": u"name.#.ext",
        "easy_padding": u"Digits:",
        "format_title": u"Image format",
        "mode_q": u"What do you want to render?",
        "top_single": u"1 image",
        "top_range": u"Animation",
        "top_multi": u"Many files in a row",
        "multi_easy_note": u"Line up separate scene files (SHOT1, SHOT2, ...) and render them one after another.",
        "image_title": u"Image",
        "format": u"Format:",
        "padding": u"Padding:",
        "filename": u"File name:",
        "nameext": u"Use name.#.ext (recommended)",
        "mb_title": u"Motion Blur",
        "mb_enable": u"Turn on",
        "mb_length": u"Length:",
        "mb_on": u"ON",
        "mb_off": u"OFF",
        "mb_applied_on": u"Motion blur is ON (length {0}).",
        "mb_applied_off": u"Motion blur is OFF.",
        "mb_applied_software": u"Motion blur turned {0} (Software has ON/OFF only).",
        "mb_failed": u"Could not change motion blur.",
        "mb_unsupported": u"Motion blur: this renderer is not supported - please set it by hand in the Render Settings.",
        "check_q_mb_on": u"Motion blur:\nON (length {0})\nIs this OK?",
        "check_q_mb_off": u"Motion blur:\nOFF\nIs this OK?",
        "mb_arnold_only": u"(Arnold only)",
        "res_title": u"Resolution",
        "width": u"Width:",
        "height": u"Height:",
        "dpi": u"dpi:",
        "output_title": u"Output",
        "folder_label": u"Save to:",
        "prefix_label": u"Prefix:",
        "prefix_placeholder": u"e.g. shot01_beauty (can be empty)",
        "multi_title": u"Render Many Files in a Row",
        "multi_note": u"Line up separate scene files (SHOT1, SHOT2, ...) and render them one after another. "
                      u"The current scene will be closed, so save it first. "
                      u"In Single mode, the Start frame is rendered. "
                      u"The file name is added to the prefix, and each file gets "
                      u"its own folder inside the save folder.",
        "add_file": u"Add Files",
        "remove_file": u"Remove Selected",
        "clear_files": u"Clear All",
        "multi_render_btn": u"Render All Files",
        "apply_btn": u"Apply Settings",
        "status_default": u"\"Apply Settings\" writes everything to the Render Settings.\n"
                          u"\"Render Now\" applies and renders right away.",
        "folder_dialog": u"Choose the save folder",
        "check_q_renderer": u"Renderer:\n{0}\nIs this OK?",
        "check_q_camera": u"Camera:\n{0}\nIs this OK?",
        "check_q_size": u"Size:\n{0} x {1}\nIs this OK?",
        "check_q_frames_single": u"Frames:\nCurrent frame only ({0})\nIs this OK?",
        "check_q_frames_range": u"Frames:\n{0} to {1} (every {2})\nIs this OK?",
        "check_q_folder": u"Save to:\n{0}\nIs this OK?",
        "check_q_folder_default": u"The project's images folder",
        "check_q_prefix": u"File name:\n{0}\nIs this OK?",
        "check_q_prefix_default": u"Scene name (automatic)",
        "check_q_pattern": u"Name pattern:\n{0}\nIs this OK?",
        "pattern_number_desc": u"name.#.ext ({0} digits)",
        "pattern_plain_desc": u"name.ext",
        "check_q_format": u"Image format:\n{0}\nIs this OK?",
        "check_q_quality": u"Quality:\n{0}\nIs this OK?",
        "check_q_quality_none": u"Keep the scene's current settings",
        "check_q_files": u"Files:\nRender {0} files in a row\nIs this OK?",
        "ok_btn": u"OK",
        "fix_btn": u"Fix it",
        "summary_title": u"All OK! Summary",
        "start_btn": u"Start Rendering",
        "done_title": u"Rendering is done",
        "back_settings_btn": u"Back to settings",
    },
}




# 製品アイコン（スケートメットのとびうおの顔を円形に切り抜いた版:
# majimeru_tobiuo_icon_circle_v1.png を 256x256 に縮小して埋め込み。
# 四隅は透明なので、ヘッダーでも窓アイコンでも円く見える）
PRODUCT_ICON_PARTS = [
    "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",
]





PRODUCT_ICON_DISPLAY_PX = 44


def product_icon_pixmap(size=PRODUCT_ICON_DISPLAY_PX):
    """製品アイコンの画像を返す（読み込めなければ空の QPixmap）"""
    pix = QtGui.QPixmap()
    try:
        pix.loadFromData(base64.b64decode("".join(PRODUCT_ICON_PARTS)))
        if size:
            pix = pix.scaled(size, size, QtCore.Qt.KeepAspectRatio,
                             QtCore.Qt.SmoothTransformation)
    except Exception:
        pass
    return pix


def _pill_style(bg, color, border, radius=14, font_size=None, bold=True):
    """丸いボタンのスタイル（文字色は必ず指定する）"""
    style = (
        "QPushButton {{ background-color: {0}; color: {1};"
        " border: 2px solid {2}; border-radius: {3}px; padding: 10px 18px;"
    ).format(bg, color, border, radius)
    if bold:
        style += " font-weight: bold;"
    if font_size:
        style += " font-size: {0}px;".format(font_size)
    style += " }"
    style += "QPushButton:pressed {{ background-color: {0}; }}".format(border)
    return style


STYLE_HEADER_BTN = _pill_style("#33517c", "#ffffff", "#8fb4dd", radius=12)
STYLE_NORMAL = _pill_style("#c9d9ee", "#17202a", "#54606e")
STYLE_BIG = _pill_style("#c9d9ee", "#17202a", "#54606e", radius=18, font_size=15)
STYLE_YELLOW = _pill_style("#ffd83d", "#000000", "#a8860a", radius=18, font_size=15)
STYLE_ORANGE = _pill_style("#ff9f2e", "#000000", "#a35f08", radius=16, font_size=14)
STYLE_QUALITY_ON = _pill_style("#4e9a51", "#ffffff", "#2f6b33", radius=16, font_size=14)
STYLE_QUALITY_OFF = _pill_style("#e8eef5", "#17202a", "#8a99a8", radius=16, font_size=14)

# セクション見出し（QGroupBox のタイトル）を全部強くする。
# 太字・大きめ・左に琥珀色の縦帯・上下の余白広め。
# ダイアログ全体のスタイルとして当てるので、両画面の全見出しに効く
STYLE_GROUPBOX = (
    "QGroupBox { border: 1px solid #4a5a6e;"
    " border-left: 4px solid #f5a623; border-radius: 6px;"
    " margin-top: 16px; padding-top: 14px; }"
    "QGroupBox::title { subcontrol-origin: margin; left: 12px;"
    " padding: 0 4px; color: #f5a623;"
    " font-size: 14px; font-weight: bold; }")
# 「何をレンダーする？」専用（画面の主役の問いとして一段強く）
STYLE_GROUPBOX_STRONG = (
    "QGroupBox { border: 1px solid #4a5a6e;"
    " border-left: 6px solid #f5a623; border-radius: 6px;"
    " margin-top: 18px; padding-top: 14px; }"
    "QGroupBox::title { subcontrol-origin: margin; left: 12px;"
    " padding: 0 4px; color: #f5a623;"
    " font-size: 16px; font-weight: bold; }")

# 「かんたん」画面の論理グラフ導線（セクション間の下向き矢印）。
# 矢印は「下のセクション」の真上にくっつけて置き、そのセクションと
# 表示／非表示を共にする（矢印だけ浮く・二重になる事故の防止）。
# 記号だけなので、日本語／English の切替は不要
FLOW_ARROW_TEXT = u"▼"
FLOW_ARROW_HEIGHT = 22
STYLE_FLOW_ARROW = (
    "QLabel { color: #f5a623; font-size: 17px; font-weight: bold; }")


def _fix_vertical(widget):
    """ウィジェットの縦を Fixed にして、レイアウトに潰されないようにする"""
    try:
        widget.setSizePolicy(QtWidgets.QSizePolicy.Expanding,
                             QtWidgets.QSizePolicy.Fixed)
    except Exception:
        pass


def _maya_main_window():
    ptr = omui.MQtUtil.mainWindow()
    return wrapInstance(int(ptr), QtWidgets.QWidget) if ptr else None


def _available_renderers():
    """シーンで使えるレンダラーだけを返す [(値, 表示名), ...]"""
    result = []
    for value, label, plugin in RENDERER_CANDIDATES:
        if plugin is None:
            result.append((value, label))
            continue
        try:
            if cmds.pluginInfo(plugin, query=True, loaded=True):
                result.append((value, label))
        except Exception:
            pass
    # 現在のレンダラーが候補に無ければ（プラグイン未読込など）先頭に追加
    try:
        current = cmds.getAttr("defaultRenderGlobals.currentRenderer")
    except Exception:
        current = None
    if current and current not in [v for v, _ in result]:
        result.insert(0, (current, current))
    return result


def _list_cameras():
    """[(トランスフォーム名, レンダリング可能か), ...] 既定カメラも含む"""
    cams = []
    for shape in cmds.ls(type="camera") or []:
        parent = cmds.listRelatives(shape, parent=True, fullPath=True) or []
        if not parent:
            continue
        name = parent[0]
        try:
            renderable = bool(cmds.getAttr(shape + ".renderable"))
        except Exception:
            renderable = False
        cams.append((name, renderable))
    return cams


def _set_attr_guarded(node, attr, value):
    """属性がある時だけ書く（無いレンダラーでも壊れないように）"""
    try:
        if not cmds.objExists(node):
            return False
        if not cmds.attributeQuery(attr, node=node, exists=True):
            return False
        cmds.setAttr(node + "." + attr, value)
        return True
    except Exception:
        return False




def _apply_title_logotype(label):
    """ヘッダーのタイトルをロゴタイプ風にする（極太900・16pt・字間・影）"""
    label.setStyleSheet(
        "color: #ffffff;"
        " font-family: 'Yu Gothic UI', 'Hiragino Sans', 'Noto Sans JP',"
        " sans-serif;"
        " font-size: 16pt; font-weight: 900; letter-spacing: 1px;")
    try:
        font = QtGui.QFont()
        try:
            font.setFamilies(["Yu Gothic UI", "Hiragino Sans",
                              "Noto Sans JP", "sans-serif"])
        except Exception:
            font.setFamily("Yu Gothic UI")
        try:
            font.setWeight(QtGui.QFont.Weight.Black)
        except Exception:
            font.setWeight(QtGui.QFont.Black)
        font.setPointSize(16)
        try:
            try:
                _spacing = QtGui.QFont.SpacingType.AbsoluteSpacing
            except Exception:
                _spacing = QtGui.QFont.AbsoluteSpacing
            font.setLetterSpacing(_spacing, 1.0)
        except Exception:
            pass
        label.setFont(font)
    except Exception:
        pass
    try:
        shadow = QtWidgets.QGraphicsDropShadowEffect(label)
        shadow.setBlurRadius(2)
        shadow.setOffset(1, 1)
        shadow.setColor(QtGui.QColor(0, 0, 0, 160))
        label.setGraphicsEffect(shadow)
    except Exception:
        pass


def _anchor_window(window):
    """ウィンドウへの参照を Maya 本体側に保持する（回収防止の二重化）。

    スクリプトエディタ等で exec されるとモジュールの名前空間ごと
    破棄され、モジュール変数だけでは参照が死んで窓ごと GC される
    疑いが強い。そこで QApplication（Maya が生きている限り死なない）と
    Maya メインウィンドウにも参照を持たせ、従来のモジュール変数と
    三重に保持する。
    """
    global _window_instance
    _window_instance = window
    try:
        app = QtWidgets.QApplication.instance()
        if app is not None:
            app._majimeru_render_window_v5 = window
    except Exception:
        pass
    try:
        main_win = _maya_main_window()
        if main_win is not None:
            try:
                main_win.setProperty("majimeru_render_window", window)
            except Exception:
                pass
            try:
                main_win._majimeru_render_window_v5 = window
            except Exception:
                pass
    except Exception:
        pass


def _cleanup_previous_windows():
    """このツール（全バージョン）の前回の窓とドッキング用部品を消す"""
    global _window_instance
    targets = []
    app = None
    try:
        app = QtWidgets.QApplication.instance()
    except Exception:
        app = None
    # 1) アンカー済みの前インスタンス（保持参照から確実に拾う）
    if app is not None:
        prev = getattr(app, "_majimeru_render_window_v5", None)
        if prev is not None:
            targets.append(prev)
        # v4 以前が QApplication に残したアンカーも拾う（同じ Maya の
        # 中で旧バージョンを開いていた場合の掃除）
        prev_old = getattr(app, "_majimeru_render_window_v4", None)
        if prev_old is not None:
            targets.append(prev_old)
    if _window_instance is not None:
        targets.append(_window_instance)
    # 2) タイトル／オブジェクト名で旧バージョンの窓を探す
    if app is not None:
        try:
            for widget in app.topLevelWidgets():
                try:
                    title = widget.windowTitle() or ""
                    name = widget.objectName() or ""
                except Exception:
                    continue
                if (title.startswith(u"レンダー設定 拡張版")
                        or title.startswith("Render Settings Expanded")
                        or name.startswith("MajimeruRenderExpanded")):
                    targets.append(widget)
        except Exception:
            pass
    seen = set()
    for widget in targets:
        if id(widget) in seen:
            continue
        seen.add(id(widget))
        try:
            widget.close()
        except Exception:
            pass
        try:
            widget.deleteLater()
        except Exception:
            pass
    _window_instance = None
    if app is not None:
        try:
            app._majimeru_render_window_v5 = None
        except Exception:
            pass
        try:
            app._majimeru_render_window_v4 = None
        except Exception:
            pass
    # 3) ドッキング用コントロール（全バージョン分）を消す
    names = set([WORKSPACE_CONTROL_NAME])
    try:
        for name in cmds.lsUI(type="workspaceControl") or []:
            if name.startswith("MajimeruRenderExpanded"):
                names.add(name)
    except Exception:
        pass
    for name in names:
        try:
            if cmds.workspaceControl(name, exists=True):
                cmds.deleteUI(name)
        except Exception:
            pass


class RenderExpandedWindow(MayaQWidgetDockableMixin, QtWidgets.QDialog):
    def __init__(self, parent=None):
        super(RenderExpandedWindow, self).__init__(parent)
        self.setObjectName(WINDOW_OBJECT_NAME)
        self.lang = "jp"
        # タイトルは生成直後に付ける（ドッキングした時のタブにも出る）
        self.setWindowTitle(self._s("title"))
        # 閉じてもオブジェクト自体は消さない（勝手に消える事故の防止）
        try:
            _wa_delete = getattr(QtCore.Qt, "WA_DeleteOnClose", None)
            if _wa_delete is not None:
                self.setAttribute(_wa_delete, False)
        except Exception:
            pass
        try:
            _icon_pix = product_icon_pixmap(64)
            if not _icon_pix.isNull():
                self.setWindowIcon(QtGui.QIcon(_icon_pix))
        except Exception:
            pass
        self.quality_key = None
        self._quality_btns = []
        self.size_key = None
        self._size_btns = []
        self._check_items = []
        self._check_index = 0
        self._syncing_controls = False
        self._ui_ready = False
        self.render_mode = "single"
        if not DOCKABLE:
            # ドッキングできる時は Maya 側に任せるので「常に手前」は付けない
            self.setWindowFlags(QtCore.Qt.Window | QtCore.Qt.WindowStaysOnTopHint)
        self.setMinimumWidth(460)
        self.setMinimumHeight(360)
        self._build_ui()
        self._load_current_settings()
        self._init_render_mode()
        self._apply_language()
        self._go_stage(1)
        self._show_easy()
        # ここから先は、ユーザーの変更をその場で Maya へ書いてよい
        self._ui_ready = True
        # 生成直後から Maya 側にアンカーしておく（回収防止）
        _anchor_window(self)

    # ------------------------------------------------------------- 文字
    def _s(self, key):
        return STRINGS[self.lang][key]

    # ------------------------------------------------------------- 大きさ
    def _is_docked(self):
        """Maya にドッキング中かどうか（取れなければ「浮いている」扱い）"""
        if not DOCKABLE:
            return False
        try:
            is_docked_fn = getattr(self, "isDocked", None)
            if callable(is_docked_fn):
                return bool(is_docked_fn())
        except Exception:
            pass
        try:
            if cmds.workspaceControl(WORKSPACE_CONTROL_NAME, exists=True):
                return not cmds.workspaceControl(
                    WORKSPACE_CONTROL_NAME, query=True, floating=True)
        except Exception:
            pass
        return False

    def _fit_window(self, key):
        """画面に合わせて窓の大きさを変える。

        ドッキング中は Maya のレイアウトと喧嘩するので一切触らない。
        浮いている時だけ、段階に合った大きさにする。
        """
        if self._is_docked():
            return
        size = STAGE_SIZES.get(key)
        if not size:
            return
        try:
            self.resize(size[0], size[1])
        except Exception:
            pass

    def _ensure_current_visible(self):
        """今いる画面のページが確実に見えているようにする（防御）。

        Maya 側の UI 再構築などで自窓のページが隠れてしまった場合に、
        現在のページだけを表示し直す。ウィジェットは作り直さない。
        """
        try:
            current = self.stage_stack.currentWidget()
            if current is not None and not current.isVisible():
                current.show()
        except Exception:
            pass
        try:
            current_view = self.view_stack.currentWidget()
            if current_view is not None and not current_view.isVisible():
                current_view.show()
        except Exception:
            pass

    def showEvent(self, event):
        super(RenderExpandedWindow, self).showEvent(event)
        self._ensure_current_visible()
        self._sync_dock_label()

    def _sync_dock_label(self):
        """ドッキング用コントロールのラベルを、今のタイトルに合わせる。

        Maya は workspaceControl のラベルを保存していて、再表示時に
        古いバージョン表示へ戻すことがある（実機でタイトルバーが
        v6 のまま残った）。表示・言語切替のたびに同期する。
        """
        if not DOCKABLE:
            return
        try:
            if cmds.workspaceControl(WORKSPACE_CONTROL_NAME, exists=True):
                cmds.workspaceControl(
                    WORKSPACE_CONTROL_NAME, edit=True,
                    label=self.windowTitle())
        except Exception:
            pass

    # ------------------------------------------------------------------ UI
    def _build_ui(self):
        main = QtWidgets.QVBoxLayout(self)
        main.setSpacing(10)
        main.setContentsMargins(10, 10, 10, 10)
        # セクション見出し（QGroupBox タイトル）の格上げを全体に当てる
        self.setStyleSheet(STYLE_GROUPBOX)

        # --- ヘッダーバナー（製品アイコン＋タイトル＋共作の印＋言語切替） ---
        self.header_frame = QtWidgets.QFrame()
        self.header_frame.setObjectName("MajimeruRenderHeader")
        self.header_frame.setFixedHeight(78)
        self.header_frame.setStyleSheet(
            "QFrame#MajimeruRenderHeader {"
            " background: qlineargradient(x1:0, y1:0, x2:1, y2:0,"
            " stop:0 #16233f, stop:1 #2b4a73);"
            " border-bottom: 3px solid #f5a623; }")
        header_lay = QtWidgets.QHBoxLayout(self.header_frame)
        header_lay.setContentsMargins(10, 6, 10, 9)
        header_lay.setSpacing(10)
        self.header_icon_label = QtWidgets.QLabel()
        _hpix = product_icon_pixmap(PRODUCT_ICON_DISPLAY_PX)
        if not _hpix.isNull():
            self.header_icon_label.setPixmap(_hpix)
        header_lay.addWidget(self.header_icon_label)
        title_box = QtWidgets.QVBoxLayout()
        title_box.setSpacing(1)
        self.header_title_label = QtWidgets.QLabel(self._s("title"))
        _apply_title_logotype(self.header_title_label)
        title_box.addWidget(self.header_title_label)
        self.header_subtitle_label = QtWidgets.QLabel(self._s("subtitle"))
        self.header_subtitle_label.setStyleSheet(
            "color: #c9d9ee; font-size: 11px;")
        title_box.addWidget(self.header_subtitle_label)
        header_lay.addLayout(title_box)
        header_lay.addStretch(1)
        self.lang_btn = QtWidgets.QPushButton(self._s("lang_btn"))
        self.lang_btn.setStyleSheet(STYLE_HEADER_BTN)
        self.lang_btn.clicked.connect(self._toggle_language)
        header_lay.addWidget(self.lang_btn)
        main.addWidget(self.header_frame)

        # --- 段階の目印（1. 設定 → 2. 最終確認 → 3. レンダー） ---
        step_row = QtWidgets.QHBoxLayout()
        step_row.addStretch(1)
        self.step_labels = []
        for key in ("step1", "step2", "step3"):
            lab = QtWidgets.QLabel(self._s(key))
            lab.setAlignment(QtCore.Qt.AlignCenter)
            self.step_labels.append(lab)
            step_row.addWidget(lab)
        step_row.addStretch(1)
        main.addLayout(step_row)

        # --- 段階で切り替わる画面 ---
        self.stage_stack = QtWidgets.QStackedWidget()
        self.stage_stack.addWidget(self._build_settings_page())
        self.stage_stack.addWidget(self._build_check_page())
        self.stage_stack.addWidget(self._build_done_page())
        main.addWidget(self.stage_stack)
        # かんたん⇔くわしい の双方向同期は、両画面がそろってから配線する
        self._wire_easy_sync()

    # ------------------------------------------------ 常駐バー
    def _build_mode_bar(self):
        """「何をレンダーする？」＋画面切替ボタンの常駐バー。

        設定画面（段階1）にいる間、かんたん・くわしいのどちらでも
        段階表示のすぐ下に常に出ている。モードのラジオはここに
        1組だけ作って両画面で共有する（値は絶対に食い違わない）。
        「くわしく設定する」入口もここに常駐するので消えない。
        """
        bar = QtWidgets.QWidget()
        lay = QtWidgets.QVBoxLayout(bar)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(10)

        # --- 何をレンダーする？（画面の主役の問い。一段強く出す） ---
        self.grp_mode = QtWidgets.QGroupBox(self._s("mode_q"))
        self.grp_mode.setStyleSheet(STYLE_GROUPBOX_STRONG)
        _fix_vertical(self.grp_mode)
        m_lay = QtWidgets.QHBoxLayout(self.grp_mode)
        self.top_single = QtWidgets.QRadioButton(self._s("top_single"))
        self.top_range = QtWidgets.QRadioButton(self._s("top_range"))
        self.top_multi = QtWidgets.QRadioButton(self._s("top_multi"))
        self.top_single.setChecked(True)
        for radio in (self.top_single, self.top_range, self.top_multi):
            radio.setMinimumHeight(44)
            radio.setStyleSheet("font-size: 14px; font-weight: bold;")
            _fix_vertical(radio)
            m_lay.addWidget(radio)
        lay.addWidget(self.grp_mode)

        # --- くわしく設定する／かんたんに戻る（常時表示） ---
        btn_row = QtWidgets.QHBoxLayout()
        self.to_detail_btn = QtWidgets.QPushButton(self._s("to_detail_btn"))
        self.to_detail_btn.setStyleSheet(STYLE_BIG)
        self.to_detail_btn.setMinimumHeight(44)
        _fix_vertical(self.to_detail_btn)
        self.to_detail_btn.clicked.connect(self._show_detailed)
        btn_row.addWidget(self.to_detail_btn)
        self.back_easy_btn = QtWidgets.QPushButton(self._s("back_easy_btn"))
        self.back_easy_btn.setStyleSheet(STYLE_BIG)
        self.back_easy_btn.setMinimumHeight(44)
        _fix_vertical(self.back_easy_btn)
        self.back_easy_btn.clicked.connect(self._show_easy)
        btn_row.addWidget(self.back_easy_btn)
        lay.addLayout(btn_row)
        self._update_bar_highlight()
        self.mode_bar = bar
        return bar

    def _update_bar_highlight(self):
        """常駐バーの画面切替ボタン: 今いる画面の方を光らせる。

        画質・大きさのボタンと同じ選択色（STYLE_QUALITY_ON）を
        今の画面のボタンに、もう一方には通常色（STYLE_QUALITY_OFF）
        を当てる。_go_stage(1) のたびに呼ばれるので、どの経路で
        画面を切り替えても（最終確認の「直す」含む）追従する。
        """
        if not hasattr(self, "to_detail_btn"):
            return
        detailed = getattr(self, "view_stack", None) is not None \
            and self.view_stack.currentIndex() == 1
        if detailed:
            self.to_detail_btn.setStyleSheet(STYLE_QUALITY_ON)
            self.back_easy_btn.setStyleSheet(STYLE_QUALITY_OFF)
        else:
            self.to_detail_btn.setStyleSheet(STYLE_QUALITY_OFF)
            self.back_easy_btn.setStyleSheet(STYLE_QUALITY_ON)

    def _build_settings_page(self):
        page = QtWidgets.QWidget()
        lay = QtWidgets.QVBoxLayout(page)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(10)
        # 常駐バー（モード選択＋画面切替）は段階表示のすぐ下に常に出す
        lay.addWidget(self._build_mode_bar())
        self.view_stack = QtWidgets.QStackedWidget()
        # 「かんたん」もスクロール式にする。項目が縦に潰れて重なる
        # 事故（大きさボタンが線状になる等）を防ぎ、ドッキングで
        # 高さが足りなくても全部の項目に届くように。
        # ページは独立して組み立ててから QScrollArea に一度だけ入れる
        self.easy_page = self._build_easy_view()
        self.easy_scroll = QtWidgets.QScrollArea()
        self.easy_scroll.setWidgetResizable(True)
        self.easy_scroll.setWidget(self.easy_page)
        self.view_stack.addWidget(self.easy_scroll)
        # 「くわしい」は中身が長いのでスクロール式にする。
        # 「くわしい」は独立したページとして組み立ててから、
        # QScrollArea に一度だけ入れる（後から作り直し・親の付け替えはしない）
        self.detail_page = self._build_detail_view()
        self.detail_scroll = QtWidgets.QScrollArea()
        self.detail_scroll.setWidgetResizable(True)
        self.detail_scroll.setWidget(self.detail_page)
        self.view_stack.addWidget(self.detail_scroll)
        lay.addWidget(self.view_stack)
        return page

    # ------------------------------------------------ かんたん画面
    def _flow_arrow(self, key):
        """「かんたん」の論理グラフ導線（▼）を作る。

        矢印は「下のセクションへ進む」印として、そのセクションの
        真上にくっつけて置く。key は下のセクションの名前で、
        self.easy_arrows に控える。モードで隠れるセクション
        （フレーム範囲／名前の形／複数ファイル）の矢印は、
        _update_easy_sections がセクションと一緒に隠す。
        """
        lab = QtWidgets.QLabel(FLOW_ARROW_TEXT)
        lab.setAlignment(QtCore.Qt.AlignCenter)
        lab.setStyleSheet(STYLE_FLOW_ARROW)
        lab.setFixedHeight(FLOW_ARROW_HEIGHT)
        _fix_vertical(lab)
        if not hasattr(self, "easy_arrows"):
            self.easy_arrows = {}
        self.easy_arrows[key] = lab
        return lab

    def _build_easy_view(self):
        page = QtWidgets.QWidget()
        lay = QtWidgets.QVBoxLayout(page)
        lay.setContentsMargins(0, 0, 0, 0)
        # セクション間には導線矢印（▼）が入るので、間隔は詰めて
        # 矢印が「つなぎ」に見えるようにする
        lay.setSpacing(4)
        self.easy_layout = lay

        # モード選択と「くわしく設定する／かんたんに戻る」は常駐バー
        # （_build_mode_bar）に引っ越した。設定画面にいる間、
        # かんたん・くわしいのどちらでも常に出ている
        # 導線は 常駐バー（何をレンダーする？）→ ▼ → 画質 → ▼ →
        # カメラ → … → 画像の形式 → ▼ → 最終確認へ進む、の順。
        # 矢印は必ず「下のセクション」の真上に置く

        # --- 複数ファイル（複数モードの時だけ出る。一覧は共有の1実体） ---
        # 複数モードでは主役なので、常駐バーのすぐ下に矢印つきで出す
        lay.addWidget(self._flow_arrow("multi"))
        self.grp_easy_multi = QtWidgets.QGroupBox(self._s("multi_title"))
        self.easy_multi_layout = QtWidgets.QVBoxLayout(self.grp_easy_multi)
        self.easy_multi_note = QtWidgets.QLabel(self._s("multi_easy_note"))
        self.easy_multi_note.setWordWrap(True)
        self.easy_multi_layout.addWidget(self.easy_multi_note)
        self.easy_multi_layout.addWidget(self._build_multi_panel())
        lay.addWidget(self.grp_easy_multi)

        self.grp_easy_quality = QtWidgets.QGroupBox(self._s("quality_title"))
        q_lay = QtWidgets.QVBoxLayout(self.grp_easy_quality)
        q_row = QtWidgets.QHBoxLayout()
        q_row.setSpacing(10)
        for key in QUALITY_KEYS:
            btn = QtWidgets.QPushButton(self._s("q_" + key))
            btn.setMinimumHeight(44)
            _fix_vertical(btn)
            btn.clicked.connect(lambda _=False, k=key: self.apply_quality_preset(k))
            self._quality_btns.append((key, btn))
            q_row.addWidget(btn)
        q_lay.addLayout(q_row)
        q_lay.setSpacing(10)
        self.easy_quality_note = QtWidgets.QLabel(self._s("q_note_none"))
        self.easy_quality_note.setWordWrap(True)
        q_lay.addWidget(self.easy_quality_note)
        lay.addWidget(self._flow_arrow("quality"))
        lay.addWidget(self.grp_easy_quality)

        self.grp_easy_camera = QtWidgets.QGroupBox(self._s("camera"))
        c_lay = QtWidgets.QHBoxLayout(self.grp_easy_camera)
        c_lay.setSpacing(10)
        self.easy_camera_combo = QtWidgets.QComboBox()
        c_lay.addWidget(self.easy_camera_combo, 1)
        self.easy_reload_btn = QtWidgets.QPushButton(self._s("refresh"))
        self.easy_reload_btn.setStyleSheet(STYLE_NORMAL)
        self.easy_reload_btn.clicked.connect(self._refresh_cameras)
        c_lay.addWidget(self.easy_reload_btn)
        lay.addWidget(self._flow_arrow("camera"))
        lay.addWidget(self.grp_easy_camera)

        self.grp_easy_size = QtWidgets.QGroupBox(self._s("size_title"))
        s_lay = QtWidgets.QVBoxLayout(self.grp_easy_size)
        s_row = QtWidgets.QHBoxLayout()
        s_row.setSpacing(10)
        for label, w, h in RESOLUTION_PRESETS:
            btn = QtWidgets.QPushButton(label)
            btn.setStyleSheet(STYLE_NORMAL)
            btn.setMinimumHeight(44)
            _fix_vertical(btn)
            btn.clicked.connect(lambda _=False, w=w, h=h: self._set_resolution(w, h))
            self._size_btns.append(((w, h), btn))
            s_row.addWidget(btn)
        s_lay.addLayout(s_row)
        # 今の大きさを大きな文字で出す（押した結果がその場で分かるように）
        self.easy_size_current_label = QtWidgets.QLabel("")
        self.easy_size_current_label.setStyleSheet(
            "font-size: 16px; font-weight: bold; color: #e8eef5;")
        self.easy_size_current_label.setMinimumHeight(26)
        _fix_vertical(self.easy_size_current_label)
        s_lay.addWidget(self.easy_size_current_label)
        lay.addWidget(self._flow_arrow("size"))
        lay.addWidget(self.grp_easy_size)

        # --- フレーム（何コマから何コマまで） ---
        self.grp_easy_frame = QtWidgets.QGroupBox(self._s("frame_title"))
        fr_lay = QtWidgets.QHBoxLayout(self.grp_easy_frame)
        fr_lay.setSpacing(10)
        self.easy_mode_single = QtWidgets.QRadioButton(self._s("easy_single"))
        self.easy_mode_range = QtWidgets.QRadioButton(self._s("range"))
        self.easy_mode_single.setChecked(True)
        fr_lay.addWidget(self.easy_mode_single)
        fr_lay.addWidget(self.easy_mode_range)
        self.lbl_easy_start = QtWidgets.QLabel(self._s("easy_start"))
        fr_lay.addWidget(self.lbl_easy_start)
        self.easy_start_spin = QtWidgets.QSpinBox()
        self.easy_start_spin.setRange(-100000, 100000)
        self.easy_start_spin.setValue(1)
        fr_lay.addWidget(self.easy_start_spin)
        self.lbl_easy_end = QtWidgets.QLabel(self._s("easy_end"))
        fr_lay.addWidget(self.lbl_easy_end)
        self.easy_end_spin = QtWidgets.QSpinBox()
        self.easy_end_spin.setRange(-100000, 100000)
        self.easy_end_spin.setValue(48)
        fr_lay.addWidget(self.easy_end_spin)
        fr_lay.addStretch(1)
        lay.addWidget(self._flow_arrow("frame"))
        lay.addWidget(self.grp_easy_frame)

        # --- モーションブラー（止まっている絵でも効くので常に出す） ---
        # ON/OFF はピルボタン（選んだ方が光る）。長さは ON の時だけ触れる。
        # 値の正本はくわしい側（mb_check / mb_length_spin）で、
        # ここはその鏡＋即時反映の入口
        self.grp_easy_mb = QtWidgets.QGroupBox(self._s("mb_title"))
        mb_lay = QtWidgets.QHBoxLayout(self.grp_easy_mb)
        mb_lay.setSpacing(10)
        self.easy_mb_on_btn = QtWidgets.QPushButton(self._s("mb_on"))
        self.easy_mb_off_btn = QtWidgets.QPushButton(self._s("mb_off"))
        for _mb_btn, _mb_on in ((self.easy_mb_on_btn, True),
                                (self.easy_mb_off_btn, False)):
            _mb_btn.setMinimumHeight(44)
            _fix_vertical(_mb_btn)
            _mb_btn.clicked.connect(
                lambda _=False, on=_mb_on: self._set_easy_mb(on))
            mb_lay.addWidget(_mb_btn)
        self.lbl_easy_mb_length = QtWidgets.QLabel(self._s("mb_length"))
        mb_lay.addWidget(self.lbl_easy_mb_length)
        self.easy_mb_length_spin = QtWidgets.QDoubleSpinBox()
        self.easy_mb_length_spin.setRange(0.0, 2.0)
        self.easy_mb_length_spin.setSingleStep(0.1)
        self.easy_mb_length_spin.setValue(0.5)
        mb_lay.addWidget(self.easy_mb_length_spin)
        mb_lay.addStretch(1)
        lay.addWidget(self._flow_arrow("blur"))
        lay.addWidget(self.grp_easy_mb)

        self.grp_easy_folder = QtWidgets.QGroupBox(self._s("folder_title"))
        f_lay = QtWidgets.QHBoxLayout(self.grp_easy_folder)
        f_lay.setSpacing(10)
        self.easy_folder_edit = QtWidgets.QLineEdit()
        f_lay.addWidget(self.easy_folder_edit, 1)
        self.easy_browse_btn = QtWidgets.QPushButton(self._s("browse"))
        self.easy_browse_btn.setStyleSheet(STYLE_NORMAL)
        self.easy_browse_btn.clicked.connect(self._browse_folder_easy)
        f_lay.addWidget(self.easy_browse_btn)
        lay.addWidget(self._flow_arrow("folder"))
        lay.addWidget(self.grp_easy_folder)

        # --- ファイル名（プレフィックス） ---
        self.grp_easy_prefix = QtWidgets.QGroupBox(self._s("prefix_title"))
        p_lay = QtWidgets.QHBoxLayout(self.grp_easy_prefix)
        p_lay.setSpacing(10)
        self.easy_prefix_edit = QtWidgets.QLineEdit()
        self.easy_prefix_edit.setPlaceholderText(self._s("prefix_placeholder"))
        p_lay.addWidget(self.easy_prefix_edit, 1)
        lay.addWidget(self._flow_arrow("prefix"))
        lay.addWidget(self.grp_easy_prefix)

        # --- 名前の形（名前.拡張子／名前.番号.拡張子＋桁数） ---
        # くわしい側の name.#.ext チェックと桁数スピンと同じ値を扱う
        self.grp_easy_pattern = QtWidgets.QGroupBox(self._s("pattern_title"))
        pat_lay = QtWidgets.QHBoxLayout(self.grp_easy_pattern)
        pat_lay.setSpacing(10)
        self.easy_pat_plain = QtWidgets.QRadioButton(self._s("pat_plain"))
        self.easy_pat_number = QtWidgets.QRadioButton(self._s("pat_number"))
        self.easy_pat_number.setChecked(True)
        pat_lay.addWidget(self.easy_pat_plain)
        pat_lay.addWidget(self.easy_pat_number)
        self.lbl_easy_padding = QtWidgets.QLabel(self._s("easy_padding"))
        pat_lay.addWidget(self.lbl_easy_padding)
        self.easy_padding_spin = QtWidgets.QSpinBox()
        self.easy_padding_spin.setRange(1, 10)
        self.easy_padding_spin.setValue(4)
        pat_lay.addWidget(self.easy_padding_spin)
        pat_lay.addStretch(1)
        lay.addWidget(self._flow_arrow("pattern"))
        lay.addWidget(self.grp_easy_pattern)

        # --- 画像の形式 ---
        self.grp_easy_format = QtWidgets.QGroupBox(self._s("format_title"))
        fmt_lay = QtWidgets.QHBoxLayout(self.grp_easy_format)
        fmt_lay.setSpacing(10)
        self.easy_format_combo = QtWidgets.QComboBox()
        for label, _code, _ext in IMAGE_FORMATS:
            self.easy_format_combo.addItem(label)
        fmt_lay.addWidget(self.easy_format_combo, 1)
        lay.addWidget(self._flow_arrow("format"))
        lay.addWidget(self.grp_easy_format)

        self.to_check_btn = QtWidgets.QPushButton(self._s("to_check_btn"))
        self.to_check_btn.setStyleSheet(STYLE_YELLOW)
        self.to_check_btn.setMinimumHeight(52)
        self.to_check_btn.clicked.connect(self._go_check)
        # 導線の最後の矢印は「最終確認へ進む」ボタンへつなぐ
        lay.addWidget(self._flow_arrow("check"))
        lay.addWidget(self.to_check_btn)

        lay.addStretch(1)
        return page

    # ------------------------------------------------ くわしい画面（v17 の全項目）
    def _build_detail_view(self):
        page = QtWidgets.QWidget()
        main = QtWidgets.QVBoxLayout(page)
        main.setContentsMargins(0, 0, 0, 0)
        main.setSpacing(10)

        # 「かんたんに戻る」は常駐バー（_build_mode_bar）に引っ越した

        # --- レンダリング実行（一番上・黄色） ---
        self.render_btn = QtWidgets.QPushButton(self._s("render_btn"))
        self.render_btn.setMinimumHeight(48)
        self.render_btn.setStyleSheet(STYLE_YELLOW)
        self.render_btn.clicked.connect(self.render_now)
        main.addWidget(self.render_btn)

        # --- レンダラー | カメラ（横並び） ---
        row = QtWidgets.QHBoxLayout()
        self.grp_renderer = QtWidgets.QGroupBox(self._s("renderer"))
        lay = QtWidgets.QVBoxLayout(self.grp_renderer)
        self.renderer_combo = QtWidgets.QComboBox()
        for value, label in _available_renderers():
            self.renderer_combo.addItem(label, value)
        lay.addWidget(self.renderer_combo)
        row.addWidget(self.grp_renderer)
        self.grp_camera = QtWidgets.QGroupBox(self._s("camera"))
        lay = QtWidgets.QHBoxLayout(self.grp_camera)
        self.camera_combo = QtWidgets.QComboBox()
        lay.addWidget(self.camera_combo, 1)
        self.reload_btn = QtWidgets.QPushButton(self._s("refresh"))
        self.reload_btn.setStyleSheet(STYLE_NORMAL)
        self.reload_btn.clicked.connect(self._refresh_cameras)
        lay.addWidget(self.reload_btn)
        row.addWidget(self.grp_camera, 1)
        main.addLayout(row)
        self._refresh_cameras()

        # --- フレーム範囲（1行に圧縮） ---
        self.grp_frame = QtWidgets.QGroupBox(self._s("frame_title"))
        lay = QtWidgets.QHBoxLayout(self.grp_frame)
        self.mode_single = QtWidgets.QRadioButton(self._s("single"))
        self.mode_range = QtWidgets.QRadioButton(self._s("range"))
        self.mode_single.setChecked(True)
        lay.addWidget(self.mode_single)
        lay.addWidget(self.mode_range)
        self.start_spin = QtWidgets.QSpinBox()
        self.start_spin.setRange(-100000, 100000)
        self.start_spin.setValue(1)
        self.end_spin = QtWidgets.QSpinBox()
        self.end_spin.setRange(-100000, 100000)
        self.end_spin.setValue(48)
        self.lbl_start = QtWidgets.QLabel(self._s("start"))
        self.lbl_end = QtWidgets.QLabel(self._s("end"))
        self.lbl_by = QtWidgets.QLabel(self._s("by"))
        lay.addWidget(self.lbl_start)
        lay.addWidget(self.start_spin)
        lay.addWidget(self.lbl_end)
        lay.addWidget(self.end_spin)
        lay.addWidget(self.lbl_by)
        self.by_spin = QtWidgets.QSpinBox()
        self.by_spin.setRange(1, 1000)
        self.by_spin.setValue(1)
        lay.addWidget(self.by_spin)
        lay.addStretch(1)
        self.mode_single.toggled.connect(lambda _c: self._update_mode_enabled())
        self.mode_range.toggled.connect(lambda _c: self._update_mode_enabled())
        main.addWidget(self.grp_frame)

        # --- 画像 | モーションブラー（横並び） ---
        row = QtWidgets.QHBoxLayout()
        self.grp_image = QtWidgets.QGroupBox(self._s("image_title"))
        lay = QtWidgets.QFormLayout(self.grp_image)
        self.format_combo = QtWidgets.QComboBox()
        for label, _code, _ext in IMAGE_FORMATS:
            self.format_combo.addItem(label)
        self.lbl_format = QtWidgets.QLabel(self._s("format"))
        lay.addRow(self.lbl_format, self.format_combo)
        self.padding_spin = QtWidgets.QSpinBox()
        self.padding_spin.setRange(1, 10)
        self.padding_spin.setValue(4)
        self.lbl_padding = QtWidgets.QLabel(self._s("padding"))
        lay.addRow(self.lbl_padding, self.padding_spin)
        self.nameext_check = QtWidgets.QCheckBox(self._s("nameext"))
        self.nameext_check.setChecked(True)
        self.lbl_filename = QtWidgets.QLabel(self._s("filename"))
        lay.addRow(self.lbl_filename, self.nameext_check)
        row.addWidget(self.grp_image)
        self.grp_mb = QtWidgets.QGroupBox(self._s("mb_title"))
        lay = QtWidgets.QVBoxLayout(self.grp_mb)
        self.mb_check = QtWidgets.QCheckBox(self._s("mb_enable"))
        lay.addWidget(self.mb_check)
        mb_row = QtWidgets.QHBoxLayout()
        self.lbl_mb_length = QtWidgets.QLabel(self._s("mb_length"))
        mb_row.addWidget(self.lbl_mb_length)
        self.mb_length_spin = QtWidgets.QDoubleSpinBox()
        self.mb_length_spin.setRange(0.0, 2.0)
        self.mb_length_spin.setSingleStep(0.1)
        self.mb_length_spin.setValue(0.5)
        mb_row.addWidget(self.mb_length_spin)
        self.lbl_mb_note = QtWidgets.QLabel(self._s("mb_arnold_only"))
        mb_row.addWidget(self.lbl_mb_note)
        mb_row.addStretch(1)
        lay.addLayout(mb_row)
        self.mb_check.toggled.connect(self.mb_length_spin.setEnabled)
        self.mb_length_spin.setEnabled(False)
        row.addWidget(self.grp_mb, 1)
        main.addLayout(row)

        # --- 解像度 ---
        self.grp_res = QtWidgets.QGroupBox(self._s("res_title"))
        lay = QtWidgets.QVBoxLayout(self.grp_res)
        size_row = QtWidgets.QHBoxLayout()
        self.width_spin = QtWidgets.QSpinBox()
        self.width_spin.setRange(16, 16384)
        self.width_spin.setValue(1280)
        self.height_spin = QtWidgets.QSpinBox()
        self.height_spin.setRange(16, 16384)
        self.height_spin.setValue(720)
        self.lbl_width = QtWidgets.QLabel(self._s("width"))
        self.lbl_height = QtWidgets.QLabel(self._s("height"))
        self.lbl_dpi = QtWidgets.QLabel(self._s("dpi"))
        size_row.addWidget(self.lbl_width)
        size_row.addWidget(self.width_spin)
        size_row.addWidget(self.lbl_height)
        size_row.addWidget(self.height_spin)
        size_row.addWidget(self.lbl_dpi)
        self.dpi_spin = QtWidgets.QSpinBox()
        self.dpi_spin.setRange(1, 1200)
        self.dpi_spin.setValue(72)
        size_row.addWidget(self.dpi_spin)
        size_row.addStretch(1)
        lay.addLayout(size_row)
        preset_row = QtWidgets.QHBoxLayout()
        for label, w, h in RESOLUTION_PRESETS:
            btn = QtWidgets.QPushButton(label)
            btn.setStyleSheet(STYLE_NORMAL)
            btn.setMinimumHeight(44)
            _fix_vertical(btn)
            btn.clicked.connect(lambda _=False, w=w, h=h: self._set_resolution(w, h))
            self._size_btns.append(((w, h), btn))
            preset_row.addWidget(btn)
        lay.addLayout(preset_row)
        main.addWidget(self.grp_res)

        # --- 画質プリセット（くわしい画面にも同じ3ボタンを置く） ---
        self.grp_detail_quality = QtWidgets.QGroupBox(self._s("quality_title"))
        q_lay = QtWidgets.QVBoxLayout(self.grp_detail_quality)
        q_row = QtWidgets.QHBoxLayout()
        q_row.setSpacing(10)
        for key in QUALITY_KEYS:
            btn = QtWidgets.QPushButton(self._s("q_" + key))
            btn.setMinimumHeight(44)
            _fix_vertical(btn)
            btn.clicked.connect(lambda _=False, k=key: self.apply_quality_preset(k))
            self._quality_btns.append((key, btn))
            q_row.addWidget(btn)
        q_lay.addLayout(q_row)
        self.detail_quality_note = QtWidgets.QLabel(self._s("q_note_none"))
        self.detail_quality_note.setWordWrap(True)
        q_lay.addWidget(self.detail_quality_note)
        main.addWidget(self.grp_detail_quality)

        # --- 出力 ---
        self.grp_output = QtWidgets.QGroupBox(self._s("output_title"))
        lay = QtWidgets.QFormLayout(self.grp_output)
        folder_row = QtWidgets.QHBoxLayout()
        self.folder_edit = QtWidgets.QLineEdit()
        self.browse_btn = QtWidgets.QPushButton(self._s("browse"))
        self.browse_btn.setStyleSheet(STYLE_NORMAL)
        self.browse_btn.clicked.connect(self._browse_folder)
        folder_row.addWidget(self.folder_edit, 1)
        folder_row.addWidget(self.browse_btn)
        self.lbl_folder = QtWidgets.QLabel(self._s("folder_label"))
        lay.addRow(self.lbl_folder, folder_row)
        self.prefix_edit = QtWidgets.QLineEdit()
        self.prefix_edit.setPlaceholderText(self._s("prefix_placeholder"))
        self.lbl_prefix = QtWidgets.QLabel(self._s("prefix_label"))
        lay.addRow(self.lbl_prefix, self.prefix_edit)
        main.addWidget(self.grp_output)

        # --- 複数ファイル連続レンダリング ---
        self.grp_multi = QtWidgets.QGroupBox(self._s("multi_title"))
        lay = QtWidgets.QVBoxLayout(self.grp_multi)
        self.multi_note = QtWidgets.QLabel(self._s("multi_note"))
        self.multi_note.setWordWrap(True)
        lay.addWidget(self.multi_note)
        # ファイル一覧パネルは「かんたん」と共有の1実体（_build_multi_panel）。
        # 置き場所は _place_multi_panel が今の画面に合わせて入れ替える
        self.detail_multi_layout = lay
        self.multi_render_btn = QtWidgets.QPushButton(self._s("multi_render_btn"))
        self.multi_render_btn.setMinimumHeight(44)
        self.multi_render_btn.setStyleSheet(STYLE_ORANGE)
        self.multi_render_btn.clicked.connect(self.render_multiple)
        lay.addWidget(self.multi_render_btn)
        main.addWidget(self.grp_multi)

        # --- 設定を反映 ---
        self.apply_btn = QtWidgets.QPushButton(self._s("apply_btn"))
        self.apply_btn.setStyleSheet(STYLE_BIG)
        self.apply_btn.setMinimumHeight(44)
        self.apply_btn.clicked.connect(self.apply_settings)
        main.addWidget(self.apply_btn)

        # --- 案内文 ---
        self.status_label = QtWidgets.QLabel(self._s("status_default"))
        self.status_label.setWordWrap(True)
        self.status_label.setStyleSheet("color: #9fc6ee;")
        main.addWidget(self.status_label)

        self._update_mode_enabled()
        self._update_quality_highlight()
        self._update_mb_highlight()
        return page

    # ------------------------------------------------ 最終確認の画面
    def _build_check_page(self):
        page = QtWidgets.QWidget()
        lay = QtWidgets.QVBoxLayout(page)
        lay.setContentsMargins(4, 4, 4, 4)
        lay.setSpacing(8)

        # 質問エリア（1項目ずつ出す）
        self.check_question_area = QtWidgets.QWidget()
        q_lay = QtWidgets.QVBoxLayout(self.check_question_area)
        q_lay.setContentsMargins(0, 0, 0, 0)
        self.check_dots_label = QtWidgets.QLabel("")
        self.check_dots_label.setAlignment(QtCore.Qt.AlignCenter)
        self.check_dots_label.setStyleSheet("font-size: 16px; color: #ffd83d;")
        q_lay.addWidget(self.check_dots_label)
        self.check_question_label = QtWidgets.QLabel("")
        self.check_question_label.setAlignment(QtCore.Qt.AlignCenter)
        self.check_question_label.setWordWrap(True)
        self.check_question_label.setStyleSheet(
            "font-size: 19px; font-weight: bold; color: #ffffff;")
        q_lay.addWidget(self.check_question_label)
        btn_row = QtWidgets.QHBoxLayout()
        self.check_fix_btn = QtWidgets.QPushButton(self._s("fix_btn"))
        self.check_fix_btn.setStyleSheet(STYLE_BIG)
        self.check_fix_btn.setMinimumHeight(46)
        self.check_fix_btn.clicked.connect(self._check_fix)
        btn_row.addWidget(self.check_fix_btn)
        self.check_ok_btn = QtWidgets.QPushButton(self._s("ok_btn"))
        self.check_ok_btn.setStyleSheet(STYLE_YELLOW)
        self.check_ok_btn.setMinimumHeight(46)
        self.check_ok_btn.clicked.connect(self._check_ok)
        btn_row.addWidget(self.check_ok_btn)
        q_lay.addLayout(btn_row)
        lay.addWidget(self.check_question_area)

        # まとめエリア（全部オッケーの後に出す）
        self.check_summary_area = QtWidgets.QWidget()
        s_lay = QtWidgets.QVBoxLayout(self.check_summary_area)
        s_lay.setContentsMargins(0, 0, 0, 0)
        self.check_summary_title = QtWidgets.QLabel(self._s("summary_title"))
        self.check_summary_title.setAlignment(QtCore.Qt.AlignCenter)
        self.check_summary_title.setStyleSheet(
            "font-size: 17px; font-weight: bold; color: #ffffff;")
        s_lay.addWidget(self.check_summary_title)
        self.check_summary_label = QtWidgets.QLabel("")
        self.check_summary_label.setWordWrap(True)
        self.check_summary_label.setStyleSheet("font-size: 14px; color: #e8eef5;")
        s_lay.addWidget(self.check_summary_label)
        self.check_start_btn = QtWidgets.QPushButton(self._s("start_btn"))
        self.check_start_btn.setStyleSheet(STYLE_YELLOW)
        self.check_start_btn.setMinimumHeight(52)
        self.check_start_btn.clicked.connect(self._start_render_from_check)
        s_lay.addWidget(self.check_start_btn)
        self.check_back_btn = QtWidgets.QPushButton(self._s("fix_btn"))
        self.check_back_btn.setStyleSheet(STYLE_NORMAL)
        self.check_back_btn.clicked.connect(self._check_fix)
        s_lay.addWidget(self.check_back_btn)
        self.check_summary_area.setVisible(False)
        lay.addWidget(self.check_summary_area)

        lay.addStretch(1)
        return page

    # ------------------------------------------------ 終わりの画面
    def _build_done_page(self):
        page = QtWidgets.QWidget()
        lay = QtWidgets.QVBoxLayout(page)
        lay.setContentsMargins(4, 4, 4, 4)
        lay.setSpacing(8)
        self.done_title_label = QtWidgets.QLabel(self._s("done_title"))
        self.done_title_label.setAlignment(QtCore.Qt.AlignCenter)
        self.done_title_label.setStyleSheet(
            "font-size: 19px; font-weight: bold; color: #ffffff;")
        lay.addWidget(self.done_title_label)
        self.done_status_label = QtWidgets.QLabel("")
        self.done_status_label.setWordWrap(True)
        self.done_status_label.setStyleSheet("font-size: 14px; color: #e8eef5;")
        lay.addWidget(self.done_status_label)
        self.done_back_btn = QtWidgets.QPushButton(self._s("back_settings_btn"))
        self.done_back_btn.setStyleSheet(STYLE_BIG)
        self.done_back_btn.setMinimumHeight(44)
        self.done_back_btn.clicked.connect(self._back_to_settings)
        lay.addWidget(self.done_back_btn)
        lay.addStretch(1)
        return page


    # ------------------------------------------------------------- helpers
    def _set_status(self, text):
        self.status_label.setText(text)

    def _set_resolution(self, w, h):
        """大きさプリセット: スピンを更新し、その場で Maya へ書き込む。

        v6: 押した瞬間に defaultResolution へ書き込み、読み戻して
        結果をステータスに正直に出す（前は「設定を反映」まで無反応で、
        変わっていないように見えた）。
        """
        self.width_spin.setValue(w)
        self.height_spin.setValue(h)
        actual_w, actual_h = w, h
        failed = False
        try:
            cmds.setAttr("defaultResolution.width", w)
            cmds.setAttr("defaultResolution.height", h)
            try:
                cmds.setAttr("defaultResolution.deviceAspectRatio",
                             float(w) / float(h))
            except Exception:
                pass
            actual_w = int(cmds.getAttr("defaultResolution.width"))
            actual_h = int(cmds.getAttr("defaultResolution.height"))
        except Exception:
            failed = True
        if failed:
            self._set_status(self._s("size_failed"))
        elif (actual_w, actual_h) == (w, h):
            self.size_key = (w, h)
            self._set_status(self._s("size_applied").format(w, h))
        else:
            # 実際に入った大きさへ UI を戻して、正直に伝える
            self.width_spin.setValue(actual_w)
            self.height_spin.setValue(actual_h)
            self.size_key = (actual_w, actual_h) \
                if (actual_w, actual_h) in RESOLUTION_DIMS else None
            self._set_status(
                self._s("size_mismatch").format(actual_w, actual_h))
        self._update_size_highlight()
        self._update_size_label()

    def _update_size_highlight(self):
        """選んでいる大きさのボタンを光らせる（かんたん／くわしい連動）"""
        for wh, btn in self._size_btns:
            if self.size_key is not None and wh == self.size_key:
                btn.setStyleSheet(STYLE_QUALITY_ON)
            else:
                btn.setStyleSheet(STYLE_QUALITY_OFF)

    def _update_size_label(self):
        """「かんたん」画面の「今の大きさ」表示をスピンの値に合わせる"""
        self.easy_size_current_label.setText(
            self._s("size_current").format(
                self.width_spin.value(), self.height_spin.value()))

    def _sync_size_from_spins(self):
        """スピンの値から、選択中プリセットと大きさ表示を合わせ直す"""
        wh = (self.width_spin.value(), self.height_spin.value())
        self.size_key = wh if wh in RESOLUTION_DIMS else None
        self._update_size_highlight()
        self._update_size_label()

    def _update_mode_enabled(self):
        is_range = self.mode_range.isChecked()
        self.start_spin.setEnabled(is_range)
        self.end_spin.setEnabled(is_range)
        self.by_spin.setEnabled(is_range)
        # かんたん側の開始/終了も同じルールで有効・無効をそろえる
        if hasattr(self, "easy_start_spin"):
            self.easy_start_spin.setEnabled(is_range)
            self.easy_end_spin.setEnabled(is_range)

    def _refresh_cameras(self):
        cams = _list_cameras()
        for combo in (self.camera_combo, self.easy_camera_combo):
            current = combo.currentData() if combo.count() else None
            combo.clear()
            first_renderable = 0
            for i, (name, renderable) in enumerate(cams):
                short = name.split("|")[-1]
                label = short + (self._s("renderable_suffix") if renderable else u"")
                combo.addItem(label, name)
                if renderable and first_renderable == 0:
                    first_renderable = i
            if current:
                idx = combo.findData(current)
                if idx >= 0:
                    combo.setCurrentIndex(idx)
                    continue
            combo.setCurrentIndex(first_renderable)

    def _browse_folder(self):
        start = self.folder_edit.text() or os.path.expanduser("~")
        folder = QtWidgets.QFileDialog.getExistingDirectory(self, self._s("folder_dialog"), start)
        if folder:
            self.folder_edit.setText(folder)
            self.easy_folder_edit.setText(folder)

    def _browse_folder_easy(self):
        start = self.easy_folder_edit.text() or os.path.expanduser("~")
        folder = QtWidgets.QFileDialog.getExistingDirectory(self, self._s("folder_dialog"), start)
        if folder:
            self.easy_folder_edit.setText(folder)
            self.folder_edit.setText(folder)

    # ------------------------------------------------ Maya への書き込み（共通部品）
    # 「設定を反映」も「変えた瞬間の即時反映」も、必ずここを通す。
    # 同じ項目を書くコードが2か所に分かれて食い違う事故を防ぐため。
    # 戻り値は (できたか, 案内文)。失敗は隠さず案内文で伝える。

    def _write_frames(self, s, batch=False):
        """フレーム範囲を defaultRenderGlobals へ書く"""
        failed = []

        def _set(attr, value):
            try:
                cmds.setAttr("defaultRenderGlobals." + attr, value)
            except Exception:
                failed.append(attr)

        if s["single"]:
            cur = s["start"] if batch else cmds.currentTime(query=True)
            _set("animation", 0)
            _set("startFrame", cur)
            _set("endFrame", cur)
            msg = self._s("frames_applied_single").format(u"{0:g}".format(cur))
        else:
            _set("animation", 1)
            _set("startFrame", s["start"])
            _set("endFrame", s["end"])
            _set("byFrameStep", s["by"])
            msg = self._s("frames_applied_range").format(s["start"], s["end"])
        # extension は実在が確認できない属性なので、ある時だけ書く
        # （無い環境でフレーム書き込み全体が失敗しないように）
        try:
            if cmds.attributeQuery("extension", node="defaultRenderGlobals",
                                   exists=True):
                cmds.setAttr("defaultRenderGlobals.extension", 1)
        except Exception:
            pass
        # 読み戻して確認する
        try:
            if int(cmds.getAttr("defaultRenderGlobals.animation")) != \
                    (0 if s["single"] else 1):
                failed.append("animation")
            elif not s["single"]:
                if int(cmds.getAttr("defaultRenderGlobals.startFrame")) != s["start"] \
                        or int(cmds.getAttr("defaultRenderGlobals.endFrame")) != s["end"]:
                    failed.append("start/end")
        except Exception:
            pass
        if failed:
            return False, self._s("frames_failed")
        return True, msg

    def _write_prefix(self, prefix):
        """ファイル名（プレフィックス）を defaultRenderGlobals へ書く"""
        try:
            cmds.setAttr("defaultRenderGlobals.imageFilePrefix",
                         prefix, type="string")
            actual = cmds.getAttr("defaultRenderGlobals.imageFilePrefix") or ""
        except Exception:
            return False, self._s("prefix_failed")
        if actual != prefix:
            return False, self._s("prefix_failed")
        shown = prefix if prefix else self._s("check_q_prefix_default")
        return True, self._s("prefix_applied").format(shown)

    def _write_name_pattern(self, name_sharp_ext, padding, single):
        """名前の形＋番号の桁数を書く。

        名前.番号.拡張子は Maya 本体の手続き
        setMayaSoftwareFrameExt("3", 0) を使う（Render Settings の
        プルダウンが実際に呼ぶもの）。名前.拡張子は "1"。
        1枚モードでは、この手続きが animation を触ってしまうので
        呼ばず、桁数だけ書く（形は範囲モードで効く）。
        """
        ok = True
        try:
            cmds.setAttr("defaultRenderGlobals.extensionPadding", padding)
            if int(cmds.getAttr("defaultRenderGlobals.extensionPadding")) != padding:
                ok = False
        except Exception:
            ok = False
        if not single:
            code = "3" if name_sharp_ext else "1"
            try:
                mel.eval('setMayaSoftwareFrameExt("{0}", 0)'.format(code))
            except Exception:
                ok = False
        if not ok:
            return False, self._s("pattern_failed")
        if name_sharp_ext:
            return True, self._s("pattern_applied_number").format(padding)
        return True, self._s("pattern_applied_plain")

    def _write_format(self, s, extra_msgs=None):
        """画像の形式を書く。Arnold の時はドライバ側も合わせる。

        Arnold 側に書く文字列は拡張子ではなくドライバのトークン
        （ARNOLD_FORMAT_TRANSLATORS。例: JPEG は "jpeg"）。
        書き込んだら必ず読み戻し、「実際に効いている形式」の
        名前で結果を伝える（意図と食い違っていたら、成功した
        ふりをせず食い違いを伝える）。
        """
        ok = True
        # --- Maya 共通: defaultRenderGlobals.imageFormat ---
        try:
            cmds.setAttr("defaultRenderGlobals.imageFormat", s["format_code"])
        except Exception:
            ok = False
        actual_code = None
        try:
            actual_code = int(cmds.getAttr("defaultRenderGlobals.imageFormat"))
        except Exception:
            ok = False
        if actual_code is None:
            return False, self._s("format_failed")
        if actual_code != s["format_code"]:
            ok = False
        actual_label = _format_label_for_code(actual_code) or s["format_label"]
        # --- Arnold: defaultArnoldDriver.aiTranslator ---
        if s["renderer"] == "arnold" and cmds.objExists("defaultArnoldDriver"):
            token = ARNOLD_FORMAT_TRANSLATORS.get(s["format_ext"])
            if token is None:
                # Arnold にはこの形式のドライバが無い（Targa）。
                # 嘘のトークンは書かず、今 Arnold 側で実際に
                # 効いている形式を読み戻して正直に伝える。
                actual_tr = None
                try:
                    actual_tr = cmds.getAttr("defaultArnoldDriver.aiTranslator")
                except Exception:
                    pass
                stay = _format_label_for_translator(actual_tr) or actual_label
                return False, self._s("format_arnold_unsupported").format(
                    s["format_label"], stay)
            try:
                cmds.setAttr("defaultArnoldDriver.aiTranslator",
                             token, type="string")
            except Exception:
                if extra_msgs is not None:
                    extra_msgs.append(self._s("format_driver_failed"))
                ok = False
            actual_tr = None
            try:
                actual_tr = cmds.getAttr("defaultArnoldDriver.aiTranslator")
            except Exception:
                pass
            if actual_tr is not None:
                # Arnold の出力形式はドライバ側で決まるので、
                # 「実際に効いている形式」はこちらで判定する
                actual_label = (_format_label_for_translator(actual_tr)
                                or actual_label)
                if actual_tr != token:
                    ok = False
        if not ok:
            if actual_label == s["format_label"]:
                return False, self._s("format_failed")
            return False, self._s("format_mismatch").format(
                s["format_label"], actual_label)
        return True, self._s("format_applied").format(actual_label)

    def _write_motion_blur(self, s):
        """モーションブラーを書く（「設定を反映」と即時反映で共通の部品）。

        Arnold: defaultArnoldRenderOptions.motion_blur_enable（0/1）と
        motion_blur_length（ON の時だけ書く。OFF の時に長さを触ると、
        次に ON にした時の長さまで変わってしまうため）。
        Maya Software: defaultRenderGlobals.motionBlur（ON/OFF のみ、
        長さの指定は無い）。それ以外のレンダラーは自動設定未対応
        として正直に伝える。書き込んだら読み戻して確認する。
        """
        on = bool(s["motion_blur"])
        length = float(s["mb_length"])
        if s["renderer"] == "arnold" and cmds.objExists("defaultArnoldRenderOptions"):
            try:
                cmds.setAttr("defaultArnoldRenderOptions.motion_blur_enable",
                             1 if on else 0)
                if on:
                    cmds.setAttr("defaultArnoldRenderOptions.motion_blur_length",
                                 length)
                if bool(cmds.getAttr(
                        "defaultArnoldRenderOptions.motion_blur_enable")) != on:
                    return False, self._s("mb_failed")
                if on and abs(float(cmds.getAttr(
                        "defaultArnoldRenderOptions.motion_blur_length"))
                        - length) > 1e-6:
                    return False, self._s("mb_failed")
            except Exception:
                return False, self._s("mb_failed")
            if on:
                return True, self._s("mb_applied_on").format(
                    u"{0:g}".format(length))
            return True, self._s("mb_applied_off")
        if s["renderer"] == "mayaSoftware":
            try:
                cmds.setAttr("defaultRenderGlobals.motionBlur",
                             1 if on else 0)
                if bool(cmds.getAttr("defaultRenderGlobals.motionBlur")) != on:
                    return False, self._s("mb_failed")
            except Exception:
                return False, self._s("mb_failed")
            return True, self._s("mb_applied_software").format(
                self._s("mb_on") if on else self._s("mb_off"))
        return False, self._s("mb_unsupported")

    # ------------------------------------------------ 変えた瞬間に反映する
    # かんたん側の変更は、その場の同期でくわしい側（値の正本）に
    # 届いた後にここへ来る。初期化中（_ui_ready が立つ前）は書かない。

    def _apply_frames_now(self):
        if not getattr(self, "_ui_ready", False) or self._syncing_controls:
            return
        _ok, msg = self._write_frames(self.collect_settings())
        self._set_status(msg)

    def _apply_prefix_now(self):
        if not getattr(self, "_ui_ready", False) or self._syncing_controls:
            return
        _ok, msg = self._write_prefix(self.collect_settings()["prefix"])
        self._set_status(msg)

    def _apply_pattern_now(self):
        if not getattr(self, "_ui_ready", False) or self._syncing_controls:
            return
        s = self.collect_settings()
        _ok, msg = self._write_name_pattern(
            s["name_sharp_ext"], s["padding"], s["single"])
        self._set_status(msg)

    def _apply_format_now(self):
        if not getattr(self, "_ui_ready", False) or self._syncing_controls:
            return
        extra = []
        _ok, msg = self._write_format(self.collect_settings(), extra)
        self._set_status(u"\n".join([msg] + extra))

    def _apply_mb_now(self):
        if not getattr(self, "_ui_ready", False) or self._syncing_controls:
            return
        _ok, msg = self._write_motion_blur(self.collect_settings())
        self._set_status(msg)

    # ------------------------------------------------ かんたん⇔くわしい の同期
    # 値の正本は「くわしい」側のコントロール（collect_settings はそちらを読む）。
    # かんたん側はその鏡。画面切替時に必ずコピーし合い、実Qtでは
    # シグナルでもその場で同期する（スタブにはスピン等のシグナルが
    # 無いので、切替時コピーが担保になる）。
    def _sync_easy_to_detail(self):
        data = self.easy_camera_combo.currentData()
        if data:
            idx = self.camera_combo.findData(data)
            if idx >= 0:
                self.camera_combo.setCurrentIndex(idx)
        self.folder_edit.setText(self.easy_folder_edit.text())
        # フレーム（モードと開始/終了）
        if self.easy_mode_range.isChecked():
            self.mode_range.setChecked(True)
            self.mode_single.setChecked(False)
        else:
            self.mode_single.setChecked(True)
            self.mode_range.setChecked(False)
        self.start_spin.setValue(self.easy_start_spin.value())
        self.end_spin.setValue(self.easy_end_spin.value())
        self._update_mode_enabled()
        # ファイル名・名前の形・桁数・形式
        self.prefix_edit.setText(self.easy_prefix_edit.text())
        self.nameext_check.setChecked(self.easy_pat_number.isChecked())
        self.padding_spin.setValue(self.easy_padding_spin.value())
        idx = self.easy_format_combo.currentIndex()
        if idx >= 0:
            self.format_combo.setCurrentIndex(idx)
        # モーションブラーの長さ（ON/OFF はボタンが正本へ直接書く）
        self.mb_length_spin.setValue(self.easy_mb_length_spin.value())

    def _sync_detail_to_easy(self):
        data = self.camera_combo.currentData()
        if data:
            idx = self.easy_camera_combo.findData(data)
            if idx >= 0:
                self.easy_camera_combo.setCurrentIndex(idx)
        self.easy_folder_edit.setText(self.folder_edit.text())
        # フレーム（モードと開始/終了）
        if self.mode_range.isChecked():
            self.easy_mode_range.setChecked(True)
            self.easy_mode_single.setChecked(False)
        else:
            self.easy_mode_single.setChecked(True)
            self.easy_mode_range.setChecked(False)
        self.easy_start_spin.setValue(self.start_spin.value())
        self.easy_end_spin.setValue(self.end_spin.value())
        self._update_mode_enabled()
        # ファイル名・名前の形・桁数・形式
        self.easy_prefix_edit.setText(self.prefix_edit.text())
        if self.nameext_check.isChecked():
            self.easy_pat_number.setChecked(True)
            self.easy_pat_plain.setChecked(False)
        else:
            self.easy_pat_plain.setChecked(True)
            self.easy_pat_number.setChecked(False)
        self.easy_padding_spin.setValue(self.padding_spin.value())
        idx = self.format_combo.currentIndex()
        if idx >= 0:
            self.easy_format_combo.setCurrentIndex(idx)
        # モーションブラーの長さと ON/OFF 表示
        self.easy_mb_length_spin.setValue(self.mb_length_spin.value())
        self._update_mb_highlight()

    # ------------------------------------------------ モード（何をレンダーするか）
    def _build_multi_panel(self):
        """複数ファイルの一覧パネル。かんたん・くわしいで共有する1実体。

        一覧もボタンもここで1回だけ作る。置き場所は _place_multi_panel が
        今表示している画面に合わせて入れ替えるので、値は絶対に食い違わない。
        """
        panel = QtWidgets.QWidget()
        lay = QtWidgets.QVBoxLayout(panel)
        lay.setContentsMargins(0, 0, 0, 0)
        self.file_list = QtWidgets.QListWidget()
        self.file_list.setMinimumHeight(120)
        lay.addWidget(self.file_list)
        file_btn_row = QtWidgets.QHBoxLayout()
        self.add_btn = QtWidgets.QPushButton(self._s("add_file"))
        self.add_btn.setStyleSheet(STYLE_NORMAL)
        self.add_btn.clicked.connect(self._add_files)
        self.del_btn = QtWidgets.QPushButton(self._s("remove_file"))
        self.del_btn.setStyleSheet(STYLE_NORMAL)
        self.del_btn.clicked.connect(self._remove_files)
        self.clear_btn = QtWidgets.QPushButton(self._s("clear_files"))
        self.clear_btn.setStyleSheet(STYLE_NORMAL)
        self.clear_btn.clicked.connect(lambda: self.file_list.clear())
        file_btn_row.addWidget(self.add_btn)
        file_btn_row.addWidget(self.del_btn)
        file_btn_row.addWidget(self.clear_btn)
        lay.addLayout(file_btn_row)
        self.multi_panel = panel
        return panel

    def _place_multi_panel(self):
        """共有のファイル一覧パネルを、今の画面の置き場へ移す"""
        if not hasattr(self, "multi_panel"):
            return
        if self.view_stack.currentIndex() == 1:
            self.detail_multi_layout.addWidget(self.multi_panel)
        else:
            self.easy_multi_layout.addWidget(self.multi_panel)

    def _update_easy_sections(self):
        """モードに合わせて、かんたん画面のセクションの表示を切り替える"""
        mode = getattr(self, "render_mode", "single")
        if hasattr(self, "grp_easy_frame"):
            self.grp_easy_frame.setVisible(mode == "range")
        if hasattr(self, "grp_easy_pattern"):
            self.grp_easy_pattern.setVisible(mode == "range")
        if hasattr(self, "grp_easy_multi"):
            self.grp_easy_multi.setVisible(mode == "multi")
        # 導線矢印は「下のセクション」と表示をそろえる。隠れる
        # セクションの矢印も一緒に隠さないと、矢印だけが浮いたり
        # 鎖が二重になったりする
        arrows = getattr(self, "easy_arrows", {})
        for _key, _grp_name in (("frame", "grp_easy_frame"),
                                ("pattern", "grp_easy_pattern"),
                                ("multi", "grp_easy_multi")):
            if _key in arrows:
                _grp = getattr(self, _grp_name, None)
                if _grp is not None:
                    arrows[_key].setVisible(_grp.isVisible())

    def _set_render_mode(self, mode):
        """「何をレンダーする？」の選択を全体にそろえる"""
        if self._syncing_controls:
            return
        self.render_mode = mode
        self._syncing_controls = True
        try:
            self.top_single.setChecked(mode == "single")
            self.top_range.setChecked(mode == "range")
            self.top_multi.setChecked(mode == "multi")
        finally:
            self._syncing_controls = False
        if mode == "single":
            self._apply_mode(False)
        elif mode == "range":
            self._apply_mode(True)
        self._update_easy_sections()
        # くわしい画面から切り替えた時も、一覧パネルが今の画面に来る
        self._place_multi_panel()

    def _init_render_mode(self):
        """起動時のモードはシーンの現在設定から決める
        （アニメーションが ON のシーンなら「アニメーション」）"""
        self._set_render_mode(
            "range" if self.mode_range.isChecked() else "single")

    def _apply_mode(self, is_range):
        """フレームのモード（1枚/範囲）を全コントロールでそろえる"""
        if self._syncing_controls:
            return
        self._syncing_controls = True
        try:
            if is_range:
                self.mode_range.setChecked(True)
                self.mode_single.setChecked(False)
                self.easy_mode_range.setChecked(True)
                self.easy_mode_single.setChecked(False)
            else:
                self.mode_single.setChecked(True)
                self.mode_range.setChecked(False)
                self.easy_mode_single.setChecked(True)
                self.easy_mode_range.setChecked(False)
            if self.render_mode != "multi":
                self.render_mode = "range" if is_range else "single"
                self.top_range.setChecked(is_range)
                self.top_single.setChecked(not is_range)
                self.top_multi.setChecked(False)
        finally:
            self._syncing_controls = False
        self._update_mode_enabled()
        self._update_easy_sections()
        self._apply_frames_now()

    def _apply_nameext(self, on):
        """名前の形（名前.拡張子／名前.番号.拡張子）を全体でそろえる"""
        if self._syncing_controls:
            return
        self._syncing_controls = True
        try:
            self.nameext_check.setChecked(on)
            if on:
                self.easy_pat_number.setChecked(True)
                self.easy_pat_plain.setChecked(False)
            else:
                self.easy_pat_plain.setChecked(True)
                self.easy_pat_number.setChecked(False)
        finally:
            self._syncing_controls = False
        self._apply_pattern_now()

    def _on_nameext_toggled(self, checked):
        """くわしい側の name.#.ext チェックが変わったら、かんたんの2択もそろえる"""
        if self._syncing_controls:
            return
        self._syncing_controls = True
        try:
            if checked:
                self.easy_pat_number.setChecked(True)
                self.easy_pat_plain.setChecked(False)
            else:
                self.easy_pat_plain.setChecked(True)
                self.easy_pat_number.setChecked(False)
        finally:
            self._syncing_controls = False
        self._apply_pattern_now()

    # ------------------------------------------------ その場同期（実Qtのシグナル用）
    def _mirror(self, setter, value):
        if self._syncing_controls:
            return
        self._syncing_controls = True
        try:
            setter(value)
        finally:
            self._syncing_controls = False

    def _on_easy_start_changed(self, value):
        if self._syncing_controls:
            return
        self._mirror(self.start_spin.setValue, value)
        self._apply_frames_now()

    def _on_detail_start_changed(self, value):
        if self._syncing_controls:
            return
        self._mirror(self.easy_start_spin.setValue, value)
        self._apply_frames_now()

    def _on_easy_end_changed(self, value):
        if self._syncing_controls:
            return
        self._mirror(self.end_spin.setValue, value)
        self._apply_frames_now()

    def _on_detail_end_changed(self, value):
        if self._syncing_controls:
            return
        self._mirror(self.easy_end_spin.setValue, value)
        self._apply_frames_now()

    def _on_by_changed(self, value):
        self._apply_frames_now()

    def _on_easy_padding_changed(self, value):
        if self._syncing_controls:
            return
        self._mirror(self.padding_spin.setValue, value)
        self._apply_pattern_now()

    def _on_detail_padding_changed(self, value):
        if self._syncing_controls:
            return
        self._mirror(self.easy_padding_spin.setValue, value)
        self._apply_pattern_now()

    def _on_easy_prefix_changed(self, text):
        self._mirror(self.prefix_edit.setText, text)

    def _on_detail_prefix_changed(self, text):
        self._mirror(self.easy_prefix_edit.setText, text)

    def _on_easy_format_changed(self, index):
        if index < 0 or self._syncing_controls:
            return
        self._mirror(self.format_combo.setCurrentIndex, index)
        self._apply_format_now()

    def _on_detail_format_changed(self, index):
        if index < 0 or self._syncing_controls:
            return
        self._mirror(self.easy_format_combo.setCurrentIndex, index)
        self._apply_format_now()

    # ------------------------------------------------ モーションブラーの同期
    def _update_mb_highlight(self):
        """かんたん側 ON/OFF ボタンの選択色と、長さスピンの有効/無効を
        くわしい側（正本）の現在値にそろえる"""
        if not hasattr(self, "easy_mb_on_btn"):
            return
        on = bool(self.mb_check.isChecked()) \
            if hasattr(self, "mb_check") else False
        self.easy_mb_on_btn.setStyleSheet(
            STYLE_QUALITY_ON if on else STYLE_QUALITY_OFF)
        self.easy_mb_off_btn.setStyleSheet(
            STYLE_QUALITY_OFF if on else STYLE_QUALITY_ON)
        self.easy_mb_length_spin.setEnabled(on)
        self.lbl_easy_mb_length.setEnabled(on)

    def _set_easy_mb(self, on):
        """かんたん側の ON/OFF ボタン。正本（くわしい側のチェック）に
        合わせて、その場で Maya へ書く"""
        if self._syncing_controls:
            return
        self._syncing_controls = True
        try:
            self.mb_check.setChecked(on)
        finally:
            self._syncing_controls = False
        self._update_mb_highlight()
        self._apply_mb_now()

    def _on_mb_toggled(self, checked):
        """くわしい側の ON/OFF チェックが変わった時（表示同期＋即時反映）"""
        if self._syncing_controls:
            return
        self._update_mb_highlight()
        self._apply_mb_now()

    def _on_easy_mb_length_changed(self, value):
        if self._syncing_controls:
            return
        self._mirror(self.mb_length_spin.setValue, value)
        self._apply_mb_now()

    def _on_detail_mb_length_changed(self, value):
        if self._syncing_controls:
            return
        self._mirror(self.easy_mb_length_spin.setValue, value)
        self._apply_mb_now()

    def _wire_easy_sync(self):
        """かんたん⇔くわしい のその場同期を配線する（両画面がそろった後に呼ぶ）"""
        # ラジオとチェックは toggled が実Qt・スタブ両方にある
        self.easy_mode_single.toggled.connect(
            lambda c: c and self._apply_mode(False))
        self.easy_mode_range.toggled.connect(
            lambda c: c and self._apply_mode(True))
        self.mode_single.toggled.connect(
            lambda c: c and self._apply_mode(False))
        self.mode_range.toggled.connect(
            lambda c: c and self._apply_mode(True))
        self.easy_pat_plain.toggled.connect(
            lambda c: c and self._apply_nameext(False))
        self.easy_pat_number.toggled.connect(
            lambda c: c and self._apply_nameext(True))
        self.nameext_check.toggled.connect(self._on_nameext_toggled)
        self.mb_check.toggled.connect(self._on_mb_toggled)
        self.top_single.toggled.connect(
            lambda c: c and self._set_render_mode("single"))
        self.top_range.toggled.connect(
            lambda c: c and self._set_render_mode("range"))
        self.top_multi.toggled.connect(
            lambda c: c and self._set_render_mode("multi"))
        # スピン・文字・コンボのシグナルは実Qtだけにある。
        # 無い環境（スタブ）では画面切替時のコピーで同期を担保する
        pairs = (
            (self.easy_start_spin, "valueChanged", self._on_easy_start_changed),
            (self.start_spin, "valueChanged", self._on_detail_start_changed),
            (self.easy_end_spin, "valueChanged", self._on_easy_end_changed),
            (self.end_spin, "valueChanged", self._on_detail_end_changed),
            (self.easy_padding_spin, "valueChanged", self._on_easy_padding_changed),
            (self.padding_spin, "valueChanged", self._on_detail_padding_changed),
            (self.easy_prefix_edit, "textChanged", self._on_easy_prefix_changed),
            (self.prefix_edit, "textChanged", self._on_detail_prefix_changed),
            (self.easy_format_combo, "currentIndexChanged", self._on_easy_format_changed),
            (self.format_combo, "currentIndexChanged", self._on_detail_format_changed),
            (self.by_spin, "valueChanged", self._on_by_changed),
            (self.easy_mb_length_spin, "valueChanged",
             self._on_easy_mb_length_changed),
            (self.mb_length_spin, "valueChanged",
             self._on_detail_mb_length_changed),
        )
        for widget, signal_name, handler in pairs:
            signal = getattr(widget, signal_name, None)
            if signal is not None:
                signal.connect(handler)
        # ファイル名は、打ち終わった時点で Maya へ書く
        for _edit in (self.easy_prefix_edit, self.prefix_edit):
            _fin = getattr(_edit, "editingFinished", None)
            if _fin is not None:
                _fin.connect(self._apply_prefix_now)

    # ------------------------------------------------ 段階の移動
    def _go_stage(self, stage):
        self.stage_stack.setCurrentIndex(stage - 1)
        if stage == 1:
            self._fit_window(
                "detail" if self.view_stack.currentIndex() == 1 else "easy")
            self._update_bar_highlight()
        elif stage == 2:
            self._fit_window("check")
        elif stage == 3:
            self._fit_window("done")
        for i, lab in enumerate(self.step_labels):
            if i == stage - 1:
                lab.setStyleSheet(
                    "font-weight: bold; color: #000000; background-color: #ffd83d;"
                    " border-radius: 10px; padding: 4px 10px;")
            elif i < stage - 1:
                lab.setStyleSheet(
                    "color: #9fe8a9; padding: 4px 10px;")
            else:
                lab.setStyleSheet("color: #8a99a8; padding: 4px 10px;")
        self._ensure_current_visible()

    def _show_easy(self):
        self._sync_detail_to_easy()
        self.view_stack.setCurrentIndex(0)
        self._place_multi_panel()
        self._go_stage(1)

    def _show_detailed(self):
        self._sync_easy_to_detail()
        self.view_stack.setCurrentIndex(1)
        self._place_multi_panel()
        self._go_stage(1)

    def _back_to_settings(self):
        self._go_stage(1)

    # ------------------------------------------------ 言語切替
    def _toggle_language(self):
        self.lang = "en" if self.lang == "jp" else "jp"
        self._apply_language()

    def _apply_language(self):
        s = self._s
        self.setWindowTitle(s("title"))
        self.header_title_label.setText(s("title"))
        self.header_subtitle_label.setText(s("subtitle"))
        for lab, key in zip(self.step_labels, ("step1", "step2", "step3")):
            lab.setText(s(key))
        # かんたん画面
        self.grp_mode.setTitle(s("mode_q"))
        self.top_single.setText(s("top_single"))
        self.top_range.setText(s("top_range"))
        self.top_multi.setText(s("top_multi"))
        self.grp_easy_multi.setTitle(s("multi_title"))
        self.easy_multi_note.setText(s("multi_easy_note"))
        self.grp_easy_quality.setTitle(s("quality_title"))
        self.grp_easy_camera.setTitle(s("camera"))
        self.grp_easy_size.setTitle(s("size_title"))
        self.grp_easy_frame.setTitle(s("frame_title"))
        self.easy_mode_single.setText(s("easy_single"))
        self.easy_mode_range.setText(s("range"))
        self.lbl_easy_start.setText(s("easy_start"))
        self.lbl_easy_end.setText(s("easy_end"))
        self.grp_easy_folder.setTitle(s("folder_title"))
        self.grp_easy_prefix.setTitle(s("prefix_title"))
        self.easy_prefix_edit.setPlaceholderText(s("prefix_placeholder"))
        self.grp_easy_pattern.setTitle(s("pattern_title"))
        self.easy_pat_plain.setText(s("pat_plain"))
        self.easy_pat_number.setText(s("pat_number"))
        self.lbl_easy_padding.setText(s("easy_padding"))
        self.grp_easy_format.setTitle(s("format_title"))
        self.grp_easy_mb.setTitle(s("mb_title"))
        self.easy_mb_on_btn.setText(s("mb_on"))
        self.easy_mb_off_btn.setText(s("mb_off"))
        self.lbl_easy_mb_length.setText(s("mb_length"))
        self.easy_reload_btn.setText(s("refresh"))
        self.easy_browse_btn.setText(s("browse"))
        self.to_detail_btn.setText(s("to_detail_btn"))
        self.to_check_btn.setText(s("to_check_btn"))
        # くわしい画面
        self.back_easy_btn.setText(s("back_easy_btn"))
        self.render_btn.setText(s("render_btn"))
        self.grp_renderer.setTitle(s("renderer"))
        self.grp_camera.setTitle(s("camera"))
        self.reload_btn.setText(s("refresh"))
        self.grp_frame.setTitle(s("frame_title"))
        self.mode_single.setText(s("single"))
        self.mode_range.setText(s("range"))
        self.lbl_start.setText(s("start"))
        self.lbl_end.setText(s("end"))
        self.lbl_by.setText(s("by"))
        self.grp_image.setTitle(s("image_title"))
        self.lbl_format.setText(s("format"))
        self.lbl_padding.setText(s("padding"))
        self.lbl_filename.setText(s("filename"))
        self.nameext_check.setText(s("nameext"))
        self.grp_mb.setTitle(s("mb_title"))
        self.mb_check.setText(s("mb_enable"))
        self.lbl_mb_length.setText(s("mb_length"))
        self.lbl_mb_note.setText(s("mb_arnold_only"))
        self.grp_res.setTitle(s("res_title"))
        self.lbl_width.setText(s("width"))
        self.lbl_height.setText(s("height"))
        self.lbl_dpi.setText(s("dpi"))
        self.grp_detail_quality.setTitle(s("quality_title"))
        self.grp_output.setTitle(s("output_title"))
        self.lbl_folder.setText(s("folder_label"))
        self.browse_btn.setText(s("browse"))
        self.lbl_prefix.setText(s("prefix_label"))
        self.prefix_edit.setPlaceholderText(s("prefix_placeholder"))
        self.grp_multi.setTitle(s("multi_title"))
        self.multi_note.setText(s("multi_note"))
        self.add_btn.setText(s("add_file"))
        self.del_btn.setText(s("remove_file"))
        self.clear_btn.setText(s("clear_files"))
        self.multi_render_btn.setText(s("multi_render_btn"))
        self.apply_btn.setText(s("apply_btn"))
        # 画質ボタンと説明文
        for key, btn in self._quality_btns:
            btn.setText(s("q_" + key))
        self._update_quality_highlight()
        self._update_mb_highlight()
        # 大きさも、選択状態と「今の大きさ」表示を言語に合わせ直す
        self._update_size_highlight()
        self._update_size_label()
        # 最終確認・終わりの画面
        self.check_ok_btn.setText(s("ok_btn"))
        self.check_fix_btn.setText(s("fix_btn"))
        self.check_back_btn.setText(s("fix_btn"))
        self.check_summary_title.setText(s("summary_title"))
        self.check_start_btn.setText(s("start_btn"))
        self.done_title_label.setText(s("done_title"))
        self.done_back_btn.setText(s("back_settings_btn"))
        # カメラ名の後ろの言葉が変わるので、カメラ一覧も作り直す
        self._refresh_cameras()
        self._sync_dock_label()
        self._ensure_current_visible()

    # ------------------------------------------------ 画質プリセット
    def _update_quality_highlight(self):
        for key, btn in self._quality_btns:
            if key == self.quality_key:
                btn.setStyleSheet(STYLE_QUALITY_ON)
            else:
                btn.setStyleSheet(STYLE_QUALITY_OFF)
        if self.quality_key:
            note = self._s("q_note_" + self.quality_key)
        else:
            note = self._s("q_note_none")
        self.easy_quality_note.setText(note)
        self.detail_quality_note.setText(note)

    def apply_quality_preset(self, key):
        """画質プリセットを今のレンダラーに合わせて書き込む"""
        self.quality_key = key
        self._update_quality_highlight()
        renderer = self.renderer_combo.currentData()
        if renderer == "arnold":
            for attr, value in ARNOLD_QUALITY[key].items():
                _set_attr_guarded("defaultArnoldRenderOptions", attr, value)
        else:
            _set_attr_guarded("defaultRenderGlobals", "percentResolution",
                              PERCENT_QUALITY[key])
        self._set_status(self._s("q_applied").format(self._s("q_" + key)))

    # ------------------------------------------------ 最終確認
    def _go_check(self):
        self._sync_easy_to_detail()
        self._build_check_items()
        self._check_index = 0
        self.check_summary_area.setVisible(False)
        self.check_question_area.setVisible(True)
        self._go_stage(2)
        self._show_check_item()

    def _build_check_items(self):
        s = self.collect_settings()
        items = []
        items.append(("renderer", self._s("check_q_renderer").format(s["renderer_label"])))
        cam = s["camera_label"] or u"―"
        items.append(("camera", self._s("check_q_camera").format(cam)))
        items.append(("size", self._s("check_q_size").format(s["width"], s["height"])))
        if s["single"]:
            try:
                cur = cmds.currentTime(query=True)
            except Exception:
                cur = s["start"]
            items.append(("frames", self._s("check_q_frames_single").format(u"{0:g}".format(cur))))
        else:
            items.append(("frames", self._s("check_q_frames_range").format(
                s["start"], s["end"], s["by"])))
        if s["motion_blur"]:
            items.append(("motionblur", self._s("check_q_mb_on").format(
                u"{0:g}".format(s["mb_length"]))))
        else:
            items.append(("motionblur", self._s("check_q_mb_off")))
        folder = s["folder"] or self._s("check_q_folder_default")
        items.append(("folder", self._s("check_q_folder").format(folder)))
        prefix = s["prefix"] or self._s("check_q_prefix_default")
        items.append(("prefix", self._s("check_q_prefix").format(prefix)))
        if getattr(self, "render_mode", "single") == "range":
            if s["name_sharp_ext"]:
                pat = self._s("pattern_number_desc").format(s["padding"])
            else:
                pat = self._s("pattern_plain_desc")
            items.append(("pattern", self._s("check_q_pattern").format(pat)))
        items.append(("format", self._s("check_q_format").format(s["format_label"])))
        if self.quality_key:
            qname = self._s("q_" + self.quality_key)
        else:
            qname = self._s("check_q_quality_none")
        items.append(("quality", self._s("check_q_quality").format(qname)))
        if getattr(self, "render_mode", "single") == "multi" \
                and self.file_list.count() > 0:
            items.append(("files", self._s("check_q_files").format(self.file_list.count())))
        self._check_items = items
        self._check_settings = s

    def _show_check_item(self):
        total = len(self._check_items)
        if self._check_index >= total:
            self._show_check_summary()
            return
        _key, question = self._check_items[self._check_index]
        dots = u"●" * (self._check_index + 1) + u"○" * (total - self._check_index - 1)
        self.check_dots_label.setText(dots)
        self.check_question_label.setText(question)

    def _check_ok(self):
        self._check_index += 1
        self._show_check_item()

    def _check_fix(self):
        # 直したい時は、設定画面の「くわしい」に戻る
        self.view_stack.setCurrentIndex(1)
        self._place_multi_panel()
        self._go_stage(1)

    def _show_check_summary(self):
        lines = []
        for _key, question in self._check_items:
            lines.append(u"・" + question.replace(u"\n", u" "))
        self.check_summary_label.setText(u"\n".join(lines))
        self.check_question_area.setVisible(False)
        self.check_summary_area.setVisible(True)

    def _start_render_from_check(self):
        if getattr(self, "render_mode", "single") == "multi" \
                and self.file_list.count() > 0:
            self.render_multiple()
        else:
            self._execute_render()
        self.done_status_label.setText(self.status_label.text())
        self._go_stage(3)

    # ------------------------------------------------ 読み込み（v17 から引き継ぎ）
    def _load_current_settings(self):
        """シーンの現在の Render Settings を UI に読み込む"""
        notes = []
        try:
            current = cmds.getAttr("defaultRenderGlobals.currentRenderer")
            idx = self.renderer_combo.findData(current)
            if idx >= 0:
                self.renderer_combo.setCurrentIndex(idx)
        except Exception:
            pass
        try:
            start = int(cmds.getAttr("defaultRenderGlobals.startFrame"))
            end = int(cmds.getAttr("defaultRenderGlobals.endFrame"))
            by = int(cmds.getAttr("defaultRenderGlobals.byFrameStep"))
            anim = bool(cmds.getAttr("defaultRenderGlobals.animation"))
            self.start_spin.setValue(start)
            self.end_spin.setValue(end)
            self.by_spin.setValue(max(1, by))
            if anim:
                self.mode_range.setChecked(True)
        except Exception:
            pass
        try:
            fmt = int(cmds.getAttr("defaultRenderGlobals.imageFormat"))
            fmt_idx = -1
            for i, (_label, code, _ext) in enumerate(IMAGE_FORMATS):
                if code == fmt:
                    fmt_idx = i
                    break
            # 選択肢に無い形式（例: Targa）の時は、黙って別の
            # 形式に変えず、プルダウンを未選択（-1）にする。
            # 「今の形式」の表示は collect_settings がシーンの
            # 現在値から正直に出す
            self.format_combo.setCurrentIndex(fmt_idx)
            self.easy_format_combo.setCurrentIndex(fmt_idx)
        except Exception:
            pass
        try:
            self.padding_spin.setValue(int(cmds.getAttr("defaultRenderGlobals.extensionPadding")))
        except Exception:
            pass
        try:
            self.width_spin.setValue(int(cmds.getAttr("defaultResolution.width")))
            self.height_spin.setValue(int(cmds.getAttr("defaultResolution.height")))
        except Exception:
            pass
        # 読み込んだ大きさに合わせて、選択中ボタンと「今の大きさ」表示も揃える
        self._sync_size_from_spins()
        try:
            self.dpi_spin.setValue(int(cmds.getAttr("defaultResolution.resolution")))
        except Exception:
            pass
        # モーションブラーの現在値（取れるレンダラーだけ）
        try:
            if cmds.objExists("defaultArnoldRenderOptions"):
                self.mb_check.setChecked(bool(cmds.getAttr("defaultArnoldRenderOptions.motion_blur_enable")))
                self.mb_length_spin.setValue(float(cmds.getAttr("defaultArnoldRenderOptions.motion_blur_length")))
            else:
                self.mb_check.setChecked(bool(cmds.getAttr("defaultRenderGlobals.motionBlur")))
        except Exception:
            pass
        # かんたん側のモーションブラー表示も現在値にそろえる
        if hasattr(self, "easy_mb_length_spin"):
            self.easy_mb_length_spin.setValue(self.mb_length_spin.value())
        self._update_mb_highlight()
        try:
            prefix = cmds.getAttr("defaultRenderGlobals.imageFilePrefix") or ""
            self.prefix_edit.setText(prefix)
        except Exception:
            pass
        # 出力フォルダの初期値: プロジェクトの images ルール → 取れなければ
        # プロジェクト直下の images フォルダを標準として入れる（エラー表示はしない）
        folder = ""
        try:
            root = cmds.workspace(query=True, rootDirectory=True)
        except Exception:
            root = ""
        if root:
            images_rule = ""
            try:
                images_rule = cmds.workspace(query=True, fileRuleEntry="images") or ""
            except Exception:
                images_rule = ""
            if images_rule:
                folder = images_rule
                if not os.path.isabs(folder):
                    folder = os.path.join(root, folder)
            else:
                folder = os.path.join(root, "images")
        if folder:
            folder = os.path.normpath(folder)
            self.folder_edit.setText(folder)
            self.easy_folder_edit.setText(folder)
        self._update_mode_enabled()
        if notes:
            self._set_status(u"\n".join(notes))

    # ---------------------------------------------------------------- core
    def collect_settings(self):
        fmt_idx = self.format_combo.currentIndex()
        if fmt_idx >= 0:
            fmt_label, fmt_code, fmt_ext = IMAGE_FORMATS[fmt_idx]
        else:
            # プルダウンが未選択 = シーンの形式が選択肢に無い
            # （例: Targa）。黙って別の形式に化けさせず、
            # シーンの現在値をそのまま使う（表示も Targa と出る）
            fmt_code = None
            try:
                fmt_code = int(cmds.getAttr(
                    "defaultRenderGlobals.imageFormat"))
            except Exception:
                pass
            if fmt_code is None:
                fmt_label, fmt_code, fmt_ext = IMAGE_FORMATS[0]
            else:
                fmt_label = (_format_label_for_code(fmt_code)
                             or u"不明な形式 ({0})".format(fmt_code))
                fmt_ext = _format_ext_for_code(fmt_code) or ""
        return {
            "renderer": self.renderer_combo.currentData(),
            "renderer_label": self.renderer_combo.currentText(),
            "camera": self.camera_combo.currentData(),
            "camera_label": self.camera_combo.currentText(),
            "single": self.mode_single.isChecked(),
            "start": self.start_spin.value(),
            "end": self.end_spin.value(),
            "by": self.by_spin.value(),
            "format_label": fmt_label,
            "format_code": fmt_code,
            "format_ext": fmt_ext,
            "motion_blur": self.mb_check.isChecked(),
            "mb_length": self.mb_length_spin.value(),
            "padding": self.padding_spin.value(),
            "name_sharp_ext": self.nameext_check.isChecked(),
            "width": self.width_spin.value(),
            "height": self.height_spin.value(),
            "dpi": self.dpi_spin.value(),
            "folder": self.folder_edit.text().strip(),
            "prefix": self.prefix_edit.text().strip(),
        }


    def apply_settings(self, batch=False, prefix_override=None, folder_override=None):
        """UI の内容を Maya の Render Settings に書き込む。(ok, messages)

        V5: 設定ごとに個別に try で守り、1つ失敗しても他は続ける。
        結果は項目ごとに案内文へ出す。解像度は書き込み後に読み戻して確認する。
        batch=True の時は連続レンダリング用（カメラ無しは各ファイルの設定を使用、
        単一フレームは「開始」の数字、prefix_override でプレフィックス差し替え）。
        """
        s = self.collect_settings()
        msgs = []
        if not s["camera"] and not batch:
            msgs.append(u"カメラが選ばれていません")
            self._set_status(u"\n".join(msgs))
            return False, msgs

        def _try(label, func):
            try:
                func()
                return True
            except Exception as exc:
                msgs.append(u"{0}: × 失敗（{1}）".format(label, exc))
                return False

        cmds.undoInfo(openChunk=True, chunkName="MajimeruRenderExpandedApply")
        try:
            # レンダラー
            if _try(u"レンダラー", lambda: cmds.setAttr(
                    "defaultRenderGlobals.currentRenderer", s["renderer"], type="string")):
                msgs.append(u"レンダラー: {0}".format(s["renderer_label"]))

            # カメラ: 選んだものだけ renderable にする
            # （参照ファイル由来などでロックされたカメラは個別にスキップ）
            if s["camera"] and cmds.objExists(s["camera"]):
                skipped = []

                def _cameras():
                    for shape in cmds.ls(type="camera") or []:
                        parent = cmds.listRelatives(shape, parent=True, fullPath=True) or []
                        if not parent:
                            continue
                        try:
                            cmds.setAttr(shape + ".renderable", parent[0] == s["camera"])
                        except Exception:
                            skipped.append(parent[0].split("|")[-1])

                _cameras()
                msgs.append(u"カメラ: {0}".format(s["camera_label"]))
                if skipped:
                    msgs.append(u"カメラ: ロック等で変更できなかったもの: {0}".format(u", ".join(skipped)))
            elif batch:
                msgs.append(u"カメラ: 各ファイルの設定をそのまま使用")

            # フレーム範囲（即時反映と同じ部品 _write_frames で書く）
            _ok_f, _msg_f = self._write_frames(s, batch=batch)
            msgs.append(_msg_f)

            # ファイル名形式＋桁数（即時反映と同じ部品で書く）
            _ok_p, _msg_p = self._write_name_pattern(
                s["name_sharp_ext"], s["padding"], s["single"])
            msgs.append(_msg_p)

            # 画像フォーマット（即時反映と同じ部品で書く）
            _ok_fmt, _msg_fmt = self._write_format(s, msgs)
            msgs.append(_msg_fmt)

            # モーションブラー（即時反映と同じ部品 _write_motion_blur で書く）
            _ok_mb, _msg_mb = self._write_motion_blur(s)
            msgs.append(_msg_mb)

            # 解像度（書き込み後に読み戻して確認）
            def _resolution():
                cmds.setAttr("defaultResolution.width", s["width"])
                cmds.setAttr("defaultResolution.height", s["height"])
                try:
                    cmds.setAttr(
                        "defaultResolution.deviceAspectRatio",
                        float(s["width"]) / float(s["height"]),
                    )
                except Exception:
                    pass

            if _try(u"解像度", _resolution):
                try:
                    actual_w = int(cmds.getAttr("defaultResolution.width"))
                    actual_h = int(cmds.getAttr("defaultResolution.height"))
                    if actual_w == s["width"] and actual_h == s["height"]:
                        msgs.append(u"解像度: {0} × {1} に設定（確認済み）".format(actual_w, actual_h))
                    else:
                        msgs.append(u"解像度: 書き込みましたが実際は {0} × {1} でした（Render Settings 側で固定されている可能性）".format(actual_w, actual_h))
                except Exception:
                    msgs.append(u"解像度: {0} × {1} に設定".format(s["width"], s["height"]))
            if _try(u"解像度(dpi)", lambda: cmds.setAttr("defaultResolution.resolution", s["dpi"])):
                msgs.append(u"解像度(dpi): {0}".format(s["dpi"]))

            # プレフィックス（即時反映と同じ部品で書く）
            prefix_value = prefix_override if prefix_override is not None else s["prefix"]
            _ok_pre, _msg_pre = self._write_prefix(prefix_value)
            msgs.append(_msg_pre)

            # 出力フォルダ: 保存先の設定は fileRule「images」
            # （fileRuleEntry は読み取り専用、renderType は現行 Maya で廃止され
            # 　fileRule に統合された — 実機の警告で確認済み）
            # 設定 → workspace.mel に保存 → 読み戻して確認
            folder_value = folder_override if folder_override is not None else s["folder"]
            if folder_value:
                folder = folder_value.replace("\\", "/")

                def _set_folder():
                    cmds.workspace(fileRule=["images", folder])
                    try:
                        cmds.workspace(saveWorkspace=True)
                    except Exception:
                        pass

                if _try(u"保存先", _set_folder):
                    shown = folder
                    try:
                        rule = cmds.workspace(query=True, fileRuleEntry="images") or ""
                        if rule:
                            if os.path.isabs(rule):
                                shown = os.path.normpath(rule)
                            else:
                                root = cmds.workspace(query=True, rootDirectory=True)
                                shown = os.path.normpath(os.path.join(root, rule))
                    except Exception:
                        pass
                    msgs.append(u"保存先: {0}（設定を確認済み）".format(shown))

            msgs.append(u"―― 設定の反映が終わりました ――")
        finally:
            cmds.undoInfo(closeChunk=True)

        self._set_status(u"\n".join(msgs))
        return True, msgs

    def render_now(self):
        s = self.collect_settings()
        if s["single"]:
            desc = u"現在のフレームをレンダービューでレンダリングします。"
        else:
            desc = u"{0} 〜 {1} フレームをシーケンスレンダリングします。\n保存先: {2}\n時間がかかる場合があります。".format(
                s["start"], s["end"], s["folder"] or u"（プロジェクトの images）"
            )
        answer = QtWidgets.QMessageBox.question(
            self,
            u"レンダリング実行の確認",
            desc + u"\nよろしいですか？",
            QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No,
            QtWidgets.QMessageBox.No,
        )
        if answer != QtWidgets.QMessageBox.Yes:
            self._set_status(u"レンダリングを中止しました")
            return
        self._execute_render()

    def _execute_render(self):
        """反映→レンダリング本体（確認ダイアログなし。最終確認からの開始でも使う）"""
        s = self.collect_settings()
        ok, _msgs = self.apply_settings()
        if not ok:
            return False
        try:
            if s["single"]:
                # レンダービューを開いて現在のフレームを描く
                mel.eval("RenderViewWindow")
                cmds.render(s["camera"])
                self._set_status(u"レンダリングしました（レンダービューを確認してください）")
            else:
                try:
                    cmds.RenderSequence()
                except Exception:
                    mel.eval("RenderSequence")
                self._set_status(u"シーケンスレンダリングを実行しました（保存先フォルダを確認してください）")
        except Exception as exc:
            self._set_status(u"レンダリングでエラーが出ました: {0}".format(exc))
            return False
        return True

    # -------------------------------------------------- 複数ファイル連続
    def _add_files(self):
        files, _ = QtWidgets.QFileDialog.getOpenFileNames(
            self, u"レンダリングするシーンファイルを選ぶ", "",
            u"Maya シーン (*.ma *.mb);;すべてのファイル (*)",
        )
        existing = [self.file_list.item(i).text() for i in range(self.file_list.count())]
        for f in files:
            if f not in existing:
                self.file_list.addItem(f)

    def _remove_files(self):
        for item in self.file_list.selectedItems():
            self.file_list.takeItem(self.file_list.row(item))

    def render_multiple(self):
        files = [self.file_list.item(i).text() for i in range(self.file_list.count())]
        if not files:
            self._set_status(u"ファイルが1つも入っていません。「ファイルを追加」で選んでください")
            return
        # 未保存の変更があるシーンは閉じられないので先に止める
        try:
            if cmds.file(query=True, modified=True):
                QtWidgets.QMessageBox.warning(
                    self, u"保存してください",
                    u"今開いているシーンに未保存の変更があります。\n"
                    u"連続レンダリングではシーンを開き直すので、先に保存してから実行してください。",
                )
                return
        except Exception:
            pass

        s = self.collect_settings()
        if s["single"]:
            frame_desc = u"単一フレーム（{0} フレーム目）".format(s["start"])
        else:
            frame_desc = u"{0} 〜 {1} フレーム（{2} おき）".format(s["start"], s["end"], s["by"])
        answer = QtWidgets.QMessageBox.question(
            self,
            u"連続レンダリングの確認",
            u"{0} 個のファイルを順番にレンダリングします。\n"
            u"フレーム: {1}\n保存先: {2}\n\n"
            u"実行中は Maya が操作できなくなります。終わるまで待ってください。\n"
            u"よろしいですか？".format(len(files), frame_desc, s["folder"] or u"（プロジェクトの images）"),
            QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No,
            QtWidgets.QMessageBox.No,
        )
        if answer != QtWidgets.QMessageBox.Yes:
            self._set_status(u"連続レンダリングを中止しました")
            return

        # 実行前のシーンを覚えておき、終わったら開き直す
        original_scene = ""
        try:
            original_scene = cmds.file(query=True, sceneName=True) or ""
        except Exception:
            original_scene = ""

        results = []
        for i, path in enumerate(files):
            base = os.path.splitext(os.path.basename(path))[0]
            self._set_status(u"連続レンダリング中: {0} / {1} 件目\n{2}".format(i + 1, len(files), path))
            QtWidgets.QApplication.processEvents()
            try:
                cmds.file(path, open=True, force=True)
                # プレフィックス: 指定があれば「指定_ファイル名」、無ければファイル名
                prefix = (s["prefix"] + "_" + base) if s["prefix"] else base
                # 保存先: 指定フォルダの中に、シーンファイル名のサブフォルダを作って分ける
                base_folder = s["folder"]
                if not base_folder:
                    try:
                        root = cmds.workspace(query=True, rootDirectory=True)
                        rule = cmds.workspace(query=True, fileRuleEntry="images") or "images"
                        base_folder = rule if os.path.isabs(rule) else os.path.join(root, rule)
                    except Exception:
                        base_folder = ""
                folder_override = None
                if base_folder:
                    sub_folder = os.path.join(base_folder, base)
                    try:
                        if not os.path.isdir(sub_folder):
                            os.makedirs(sub_folder)
                        folder_override = sub_folder
                    except Exception:
                        folder_override = None
                ok, _msgs = self.apply_settings(
                    batch=True, prefix_override=prefix, folder_override=folder_override)
                if not ok:
                    results.append(u"× {0}: 設定の反映に失敗".format(base))
                    continue
                try:
                    cmds.RenderSequence()
                except Exception:
                    mel.eval("RenderSequence")
                results.append(u"○ {0}: 完了".format(base))
            except Exception as exc:
                results.append(u"× {0}: エラー（{1}）".format(base, exc))

        # 元のシーンに戻る
        if original_scene and os.path.exists(original_scene):
            try:
                cmds.file(original_scene, open=True, force=True)
            except Exception:
                pass

        self._set_status(u"連続レンダリングが終わりました。\n" + u"\n".join(results))


_window_instance = None


def show_ui():
    """旧バージョン含め前回の窓を全部消してから、v8 だけを開く"""
    _cleanup_previous_windows()
    if DOCKABLE:
        window = RenderExpandedWindow()
        window.show(dockable=True, floating=True, area="right")
    else:
        window = RenderExpandedWindow(parent=_maya_main_window())
        window.show()
        window.raise_()
        window.activateWindow()
    # show の直後に Maya 側へアンカーする（アンカー前に GC される隙を
    # 作らない。__init__ でもアンカー済みだが、表示後の参照で上書きする）
    _anchor_window(window)
    # ドッキング用コントロールのラベルも今のタイトルに合わせる
    # （Maya が保存した旧バージョン表示が残る事故の防止）
    window._sync_dock_label()
    return window


if __name__ == "__main__":
    show_ui()
