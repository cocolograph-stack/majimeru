# ============================================================
# ##     ##    ###          ## #### ##     ## ######## ########  ##     ##
# ###   ###   ## ##         ##  ##  ###   ### ##       ##     ## ##     ##
# #### ####  ##   ##        ##  ##  #### #### ##       ##     ## ##     ##
# ## ### ## ##     ##       ##  ##  ## ### ## ######   ########  ##     ##
# ##     ## ######### ##    ##  ##  ##     ## ##       ##   ##   ##     ##
# ##     ## ##     ## ##    ##  ##  ##     ## ##       ##    ##  ##     ##
# ##     ## ##     ## ## ######  #### ##     ## ######## ##     ##  #######
#
#  Tool    : 関係まるわかり (Relationship Viewer)  v13
#  Author  : majimeru + とびうおぴょんぴょん
#  What    : 選択した物の「親・子・コンストレイン」を1つの窓で
#            パッと見せる。アウトライナーを探さなくてよい。
#  YouTube : https://www.youtube.com/@3DCGいろいろ
#  License : GPL-3.0 - free to use, modify and share.
#            Keep this note when you share it.
# ============================================================
# -*- coding: utf-8 -*-
"""
関係まるわかり v13

できること:
  - 物を選択すると、その物の「親のチェーン」「子（全部）」
    「コンストレイン（されている側／している側）」を自動で表示する
  - 一覧の名前をクリックすると、その物を選択できる
    （親をクリックすれば、その親の関係に表示が切り替わる）
  - コンストレインの行をダブルクリックすると、
    コンストレイン自体を選択できる
  - 選択を変えるたびに自動で更新される（更新ボタンでも更新できる）

起動方法:
  - このファイルを Maya の画面にドラッグ＆ドロップする
  - またはスクリプトエディタで実行する

対応: Maya 2022 以降想定（PySide6 → PySide2 フォールバック）
"""

import base64
import random

import maya.cmds as cmds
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


WINDOW_OBJECT_NAME = "MajimeruRelationshipViewerV13Window"
WORKSPACE_CONTROL_NAME = WINDOW_OBJECT_NAME + "WorkspaceControl"

CONSTRAINT_TYPES = [
    "parentConstraint",
    "pointConstraint",
    "orientConstraint",
    "scaleConstraint",
    "aimConstraint",
    "geometryConstraint",
    "normalConstraint",
    "tangentConstraint",
    "poleVectorConstraint",
]

CONSTRAINT_LABELS_SHORT = {
    "parentConstraint": (u"ペアレントコンストレイン", "Parent Constraint"),
    "pointConstraint": (u"ポイントコンストレイン", "Point Constraint"),
    "orientConstraint": (u"オリエントコンストレイン", "Orient Constraint"),
    "scaleConstraint": (u"スケールコンストレイン", "Scale Constraint"),
    "aimConstraint": (u"エイムコンストレイン", "Aim Constraint"),
    "geometryConstraint": (u"ジオメトリコンストレイン", "Geometry Constraint"),
    "normalConstraint": (u"ノーマルコンストレイン", "Normal Constraint"),
    "tangentConstraint": (u"タンジェントコンストレイン", "Tangent Constraint"),
    "poleVectorConstraint": (u"ポールベクター", "Pole Vector"),
}

DEFORMER_LABELS = {
    "skinCluster": (u"スキン（ボーンで変形）", "Skin (bones)"),
    "cluster": (u"クラスタ", "Cluster"),
    "blendShape": (u"ブレンドシェイプ（形を混ぜる）", "Blend Shape"),
    "lattice": (u"ラティス", "Lattice"),
    "ffd": (u"ラティス", "Lattice"),
    "wrap": (u"ラップ（別の物に沿う）", "Wrap"),
    "proximityWrap": (u"プロキシミティラップ", "Proximity Wrap"),
    "shrinkWrap": (u"シュリンクラップ", "Shrink Wrap"),
    "deltaMush": (u"デルタマッシュ（なめらかに）", "Delta Mush"),
    "sculpt": (u"スカルプト", "Sculpt"),
    "wire": (u"ワイヤー", "Wire"),
    "jiggle": (u"ジグル（揺れ）", "Jiggle"),
    "morph": (u"モーフ", "Morph"),
    "softMod": (u"ソフトモッド", "Soft Mod"),
    "nonLinear": (u"ノンリニア（曲げ・ねじり系）", "Non-linear"),
    "tension": (u"テンション", "Tension"),
    "solidify": (u"ソリディファイ", "Solidify"),
}

CONSTRAINT_LABELS = {
    "parentConstraint": (u"ペアレント（位置も回転も）", "Parent (position + rotation)"),
    "pointConstraint": (u"ポイント（位置だけ）", "Point (position only)"),
    "orientConstraint": (u"オリエント（回転だけ）", "Orient (rotation only)"),
    "scaleConstraint": (u"スケール（大きさだけ）", "Scale (size only)"),
    "aimConstraint": (u"エイム（向く方向）", "Aim (facing direction)"),
    "geometryConstraint": (u"ジオメトリ（面の上に乗せる）", "Geometry (on a surface)"),
    "normalConstraint": (u"ノーマル（面の向きに合わせる）", "Normal (surface direction)"),
    "tangentConstraint": (u"タンジェント（面の流れの向き）", "Tangent (surface flow direction)"),
    "poleVectorConstraint": (u"ポールベクター（ひじ・ひざの向き）", "Pole Vector (elbow / knee direction)"),
}


STRINGS = {
    "jp": {
        "title": u"関係まるわかり v13",
        "subtitle": u"選択した物の 親・子・コンストレイン を見せる窓",
        "lang_btn": u"日本語 / English",
        "selected_none": u"まだ何も選択していません",
        "selected_label": u"今見ている物： {0}",
        "parents_title": u"親（上の階層）",
        "children_title": u"子（下の階層・全部）",
        "constraints_title": u"コンストレイン",
        "deformers_title": u"デフォマ（変形させる物）",
        "refresh_btn": u"更新する",
        "none": u"（なし）",
        "hint": u"名前をクリックすると、その物を選択します。\nコンストレインの行をダブルクリックすると、コンストレイン自体を選択します。",
        "status_ready": u"物を選択すると、関係がここに出ます。",
        "status_showing": u"「{0}」の関係を表示中",
        "status_multi": u"（{0} 個選択中。先頭の物を表示しています）",
        "status_selected": u"「{0}」を選択しました",
        "status_constraint_selected": u"コンストレイン「{0}」を選択しました",
        "constrained_by": u"← {2} を動かしているのは {1}（{0}）",
        "constraining": u"→ {2} が動かしているのは {1}（{0}）",
        "deleted": u"（もう無い物でした）",
    },
    "en": {
        "title": "Relationship Viewer v13",
        "subtitle": "Shows parents, children and constraints of what you select",
        "lang_btn": u"日本語 / English",
        "selected_none": "Nothing is selected yet",
        "selected_label": "Looking at: {0}",
        "parents_title": "Parents (up the hierarchy)",
        "children_title": "Children (all descendants)",
        "constraints_title": "Constraints",
        "deformers_title": "Deformers",
        "refresh_btn": "Refresh",
        "none": "(none)",
        "hint": "Click a name to select that object.\nDouble-click a constraint row to select the constraint itself.",
        "status_ready": "Select an object and its relationships appear here.",
        "status_showing": "Showing relationships of \"{0}\"",
        "status_multi": "({0} objects selected. Showing the first one.)",
        "status_selected": "Selected \"{0}\"",
        "status_constraint_selected": "Selected the constraint \"{0}\"",
        "constrained_by": "<- {2} is driven by {1} ({0})",
        "constraining": "-> {2} drives {1} ({0})",
        "deleted": "(that object no longer exists)",
    },
}


# 共作の印: とびうおぴょんぴょんのアイコン 6種 (64px PNG, base64)
# 窓を開くたびに、この中からランダムで1つ出る
ICON_SET_PARTS = [
    [
        "iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAMAAACdt4HsAAADAFBMVEX////+///+/v////7+/v79/v7///n+/f39/f79/f3//PT8",
        "/Pz/+fH+9+/+9e749/T39PH78+r68en38er37+f17eXy7+nz7OXw7OP06+Xz6+Xz6+Tz6+Pz6+Lz6uLy6+Py6uPy6uLy6uHy6eHx",
        "6uLx6eLx6eDv6uPv6eLs6uPw6ODv6ODu59/u5t7q5uHo49/l39ri29Xd3Nzd1tDW1dLV0cvPz8vRzMfNzMfPycLKysbIx8LHxsLI",
        "xL/Jw73FxL/Cw77Cwr7EwbvBwLzAwbzBv7rBvbi/v7u/vrq+vbm9vru8vbi8vba9vLe7vLi/urS8u7a6ura5ura4ubW3uLS3t7K3",
        "trG4sq20trO0tLGzs66usrOysa2yr6qtr66wrKesq6erqqaoqqioqaSop6OkpqOno5+loJqhpaWgoZ+gn5yan6OfnZmdnJiZnJub",
        "mpabl5OXmJSWlpKWlJCXko2SlJSKlqGQkZGQkIyLj5KQjYmNjIiKjIyJioiKiIWIiIWGiIWGhoKAj5x8jJp7iph8iZV4iJZ2iJZ7",
        "h5J3hpV2hpR1h5Z0hpVzhpZ6hY51hZN0hZN0hJNzhZRzhJNyhJNxhJOEg3+Bgn+Bf3x2g49zg5F9fnx3gIlyg5Jyg5FxgpFxgpBx",
        "gY9wg5NwgpFwgZBvgZFvgZBvgY9wgI9vgJBvgI5vf41ugZBugJFugJBtgJBugI9uf49tf5Btf49uf45tf45sf45tfo5sfo9sfo5s",
        "fo1sfY1rfY5rfY1rfYxqfY19fHl6e3h8eXZ4eXd1eXx3dnV1dnR2dXNzdHNtfIlrfItqfIxpe4tqeIVtdHtmdYN0cnBxcXBwcHBv",
        "cG9rcXdubWxrbGtqaWhpZmNicHxgbHdhaW9aaHVlZWRjY2NaZG9iYmBiYF5fYGBeXVxdW1pVYGpVXGRaWlpSWmRZWFdVV1hVVVRT",
        "UlFOVl9MU1tMUlhQUFBJUFhNTk5LS0tISktBSlNDRUdCQUI7PD42NzowLy8fHx4ICAgDAwMBAQEAAABmFURgAAAO0ElEQVR42m1W",
        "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",
    ],
    [
        "iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAMAAACdt4HsAAADAFBMVEX//vj/+/P++PD+9u788+z69Oz68er38en37ubz7+fy7eX2",
        "7OT07OX06+Xz7OXz6+Tz6+Pz6uLy6+Ty6uPx6uLv6+Lv6uLz6eHy6eHy6eDy6ODx6eLx6eDx6ODw6eHw6OHw6N/u6OLs6eHv59/u",
        "5t7t5t7r5t/q4tvj3NXc1s/X0crS0cvQzcjNzcjMzMfMycTNxr/Jx8LGx8LFxcDIxL7Ew7/FwbvDxL/Cwr3CwLvAwbzAwLu/v7rC",
        "vre/vrm9vri9vLi8vbi7vLe8u7W6u7a8t7C4ubW4uLS3t7O2trO2tK+0tbCytLC1sauxsKywr6qur6qvrKeuqKOqrq+qq6aqqaWm",
        "qaeopqKjpqanpJ+kpKCio5+joZyinpmfoJ2fnZmanqCanJqbmZWXmJSZlpGVlpSVko6Rko6SkIuQjYiLkZWMjYqBkJ18jZyEjJCL",
        "ioaGiox7iph4ipmLiIOIiIWGh4WFhICDg4CFgXx6iJZ4iJZ3iJeBgn95hZJ2iJd1hpV0hpV1hZR1hZJ0hZR1hJN0hJN1gpFzhZRy",
        "hJRzhJJxhJVzg5Jyg5Nzg5Fxg5JygpJxgpJygo9wgpFxgZBwgZFwgZBvgZGCf3x+f3t2f4dwgI9vgJFvgI9vf5Bvfo5ugJBugI9u",
        "f5Buf49uf45ufo59fHp7e3h5eHh6dnN0eX12dnV1dXJydHZtgJBtf5Btf49sf49tf45tfpBtfo5rfo5sfo1sfY5sfYtrfY1rfI1q",
        "fIxre4ppe4ppeYdndYN0c3FycnJycG5ucXFub29vbWtsbWxramhpaWdmcn1icH1gbXhkaW1caHRmZmRkZWNkY2JdZW1YZXBjYWBg",
        "YGBdXVxcXFxcWlhWYGlWXGFaWVpRWWJYV1ZVVVZSVllTU1NRUU9NVmBMVF1NUVdOTk5MS0pFTFRJSEdGRkVBRUs/P0A5PUI3ODkx",
        "MzcrLS8kJSYfICEZGRkSEhMJCgsFBQUDAwMCAgMCAgICAgEBAgICAQIBAQIBAQEAAQEBAAEAAAEAAADS+Kj4AAAOm0lEQVR42o2W",
        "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",
        "gg==",
    ],
    [
        "iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAMAAACdt4HsAAADAFBMVEX///r//Pb/+vP/+PH89/D+9u/89Oz69O768uv48ev48Or2",
        "8er37+f27uj37ej17uf17ebz7ej17OX07Ob07OT16+X06+X06+Pz7OTz6+Tz6+Pz6+L06uLz6uPz6uHy6+Ty6uPy6uLw6uXz6eLx",
        "6eLw6OLt6OPs5d/o4dvi3NXe19DU083SzsnNzsfQy8TLysPKysTIysPHyMPKx8LHxsDFxcDHw73Ew77Cw73CwrzDwbvBwLrAwbu/",
        "wLrAvri+v7m9vbe/vLe8vLW9urW5urS4uLK4trC3sayysq2xsKuyrqisraisqqasp6Klq6+np6KmpaClo56hop2inpmen5ydnZid",
        "m5aam5aamJOXoaqUnaaQm6SQmZ2VlJGVk4+MlJmUkIyQkIyPj4uRjYqLjo2Li4eMiYaIiIWJhoKAjZd6jJt6iph9iZSFhoKEhICA",
        "hYd4ipl3iJd2h5Z3hpN1hpV0hpV1hZFzhZR2hJB0hJJ0g5BzhJJzg5Jzg5Fzg5Byg5GDgX2BgX59goNzgpBzgY5ygpJygpFygo9y",
        "gZBxgpFxgpBxgZFxgZBxgo9xgY9xgY5xgY1xgI5wgpFwgZBwgY5wgJBwgI9wgI5wgI1+fnt/fHl8e3h7eXdyf4lwf45wf4xwfox1",
        "en96eHV2dnV0dnZ0dHFzc3B0cG1xcnNwcXBvgZBvgJBvgI9ugI9vgI5ugI5vf49vf45vf41vf4xuf45tf49uf41ufo5vfoxufott",
        "fo1ufYptfYpsfYtreohpd4RodYFpcnpicX5vbmtqbXBsa2hpamloaGZibnlha3RjaGxdaHNlZWRiZWhjYmBZZG5VYm5ZYGZcXFtV",
        "XWZZWFdUWFxRXWhRWmROWGJVVFNPU1dPT09NTEtJU11HUVtIT1dETVZISktGRkVBSE9BRUpCQkE8QUc5Oz0zNjkvMDQmKS0gIiQd",
        "HR4ZGRoUFRYRERELCwwHCAgGBgYEBAQDAwMCAwMCAgMCAgICAgEBAgIBAQIBAQEAAQEBAAEAAAEAAADdfz8cAAAJHElEQVR42u2X",
        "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",
        "DuMAfo1isgAAAABJRU5ErkJggg==",
    ],
    [
        "iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAMAAACdt4HsAAADAFBMVEX//vr++fP+9u/69u/88+378uv18uz58Oj37+j37efz7ufy",
        "7OT06uTz6+Tz6uPz6ePy6+Ty6uPy6uLy6eLx6uLx6eLw6eDu6uLy6ODw6ODv59/s5+Ds5t/q493m39ng2NLW083Wz8jR0MvOzcjP",
        "y8XOx8DJycTHx8HIxr/HxcDFxcDHw77Ew77Dw77Cwr7EwLnCwLvBwLvDvrfAwby/wLu/v7q/vri9vrm8vbi/vLa8vLe7vLe+ubO6",
        "urW8t7G4ubW3uLO3t7K2trG4tK+0s66zsq6ysq2wsKyxrqqtrqmvq6auqKOrrKipqqepqaWpqKSppqKlpaKoo56lo5+ko5+jo56f",
        "oaCgoJufnpmdnpqem5aampaal5KXlpKWlZGTlZGSk5GSko6UkYyQkI2RjomOjoqOi4eLioeIi4uIiYWJiIR8jZx5iZh3iJaJhoKF",
        "hoKFg3+Dgn98hYt2hpR1h5V1hpV1hZV1hZN0hJN0g5FzhZRzhJNzg5Jyg5Jzg5Fwg5JygpJzgpFygpBwgpFvgpGCgXyBfnt+f3x/",
        "fXl4f4RxgZBxgI9+fHh7e3p7eXV4eXd2d3VwgZBwgI9vgZBvgI9vgI5wf5Bvf45uf45vf41ufo5ufo1ufoxufIltgI5tf45tf41t",
        "fo1sfo1tfYxsfYxrfYxsfItsfIprfItqfItre4pqeolpeolqeIZqdoNnd4V1dHFzdHNzcnBxcXFtcnlvcHJvbm1tbW1rbnJubGps",
        "a2lrampodIFkc4Flb3tna3RjbHZea3hmZ21oZ2RgaHJaZ3NlZGNlYmFhZGpiYmFhYF5fX15fXlxYZHBbYGdUYGxcXWBVXWhcW1pY",
        "WVtYV1dXVlNSW2VQWGJQV2BRVVlSUlJPUVRNTU5JUlxHTldITVRLSkpESVBFRUVAQ0Y/P0E9PDs5PEE3NzgxNDgsLS8nJiYgICEa",
        "GhwVFhcSEhMODg8ICAkGBgcEBAQDAwMCAwMCAgMCAgICAgEBAgICAQIBAQIBAQEBAQAAAQEAAAEAAACkNUWUAAAM1klEQVR42rWW",
        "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",
    ],
    [
        "iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAMAAACdt4HsAAADAFBMVEX//vr++vT++PH+9e369O358On38Oj27eXy7+nz7OT16+P0",
        "6+Pz6+Tz6+Pz6uPy6+Py6uLw6uPt6uLz6eHy6eDx6eHx6ODw6eLv6N/w5t7t6OHq6OLt5t7s5Nzn4tzn39ff29TY08zUz8nPz8rS",
        "zMXNy8bLysTJycTKxsHGxsHHw7zExcDDwr7FwLrDwLnBwbzBv7u+v7q+vrnBvba9vLe8vLe+ubS7urW6u7a5urW5ubW5uLS3uLO5",
        "uLG6trG3trG2trG1trG3s660tLCzsq6wsrGusK2yrqmvrqqsramtq6atqKOpq6qnqKWop6KlpqSopJ+jpJ+kop2kn5qfoqKhoZyf",
        "n52enZmem5aam5ebmZSblpGWmZuWl5SSlpaUlJCQk5KTkY2QkIyPj4uFj5iOjYmMjImKi4eKiYWJh4N8i5l6i5mHhoOChod4iZl3",
        "iJd3h5Z0h5d2hpV0hpZ1hZR0hZRzhZRyhZaFhICFgX2Bgn5/gH2Bfnl/fnt9fnp1hJJzhJNyhJN0gpB4fYJxg5Rxg5JwgpNwgpBw",
        "gZJvgZJvgY9wgJFvgJFwgI5wfo5ugZFugJJugI9tgJBtf5Ftf49sf5BtfpBsfpBsfo1rfo9sfY9tfYxrfY5rfI5qfI1pfY17enZ4",
        "eXZ5dnN1eHp0dXRzdHN0cnBycnJxcXBxb2xqe45se4hpe4xpeIZnd4ZtcHNtbm9kcoBib3xtbWtrbGpra2pqa25na3VoamxoaWpn",
        "aGtnZ2ZoZ2NlZGJia3Zea3hgZ3NjZGdcZG5hYmFhX11cYWdUYGxeXVxcXFtcW1laXF5aWlpYWFZRXGhSWF9TV1xTVllUVFNRVFhS",
        "UVBPUlVKU15OTk1LTVFMS0lGTFRHSEpFRUdDQkQ/Q0g9Pj85OTo1NTYxNTswMTMsLTAlJicdHiEbHB0YGBoSEhMODg8LCwwJCQkG",
        "BgcFBQUEBAQEAwMDAwQDAwMDAwIDAgMCAwICAgMCAgIBAgICAQEBAQIBAQEBAQAAAQEBAAAAAAEAAAD4rSmSAAANl0lEQVR42pWX",
        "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",
    ],
    [
        "iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAMAAACdt4HsAAADAFBMVEX//vn/+vP++PD99O359Ov68er47+f27+j17eXz7OX06+Xz",
        "6+T06+Pz6+Pz6+Ly7OPu7ODz6uPy6uPy6uLy6uHx6uHv6uHy6eLy6eDx6eLx6eDw6eDw6OHw6N/v6ODu6eHs6OHv5+Du59/v5t7s",
        "5t/r49zm4Njf19DV1M7Sz8nNzcjNysbPyMHKysXIyMPIx8PIxcDFxcDDxL/Cw77Fwr3EvrjBwLvAwLu/v7u/vrm+v7q9vrm9vbi/",
        "u7W8u7e7u7a6u7i5urW4ubS7uLO3uLO5t7G5tbC2t7G1tbC1tK+ys66us7aysKuwsKuxrqmsrqywq6asq6apqqaoqKSop6Kmo5+j",
        "pKKhoZ2hn5men5yYnqOem5abm5aZmpaamJOZlJCVlpOTko6LlaCOkZGTj4uPj4uNjouNi4eMiYSCjpqHiYaIh4KGh4OChod7jJt7",
        "ipd5iZd6iJd3iJZ5h5V3h5Z1h5Z4hpR2hpV1hpSGhICCg4CBgH13hZJ1hZR+gIF2g5B0hZV0hJN0hJJzg5Nzg5BzgZByhJNxg5Ry",
        "g5Jxg5FygpJxgpFygo9xgZJxgZBxgI5wgpJvgpBwgZJvgZJwgZBugZBvgJJwgJBugJBuf5Ftf5Fvf45tf45sf49+fnp+e3h7fHtw",
        "fYtufo9ufY9tfpBtfo5tfY56end4d3VyeH51dXV1dHJzc3JzcXBxcnNwcG9sfpBsfo5sfZBsfY5sfY1sfI5rfI5qfI5rfIxre41q",
        "e41reoppeoxpe4lpeYhndoVoc39jcoBvbm1ubWpsbW1tbGxra2tqampjbnlmam5oaGdgbXpeaXVoZ2ZmZmVkZmhjY2JiYWBcZG1W",
        "Ym9fX15VX2pdXFtaW11ZWFdWVlVRW2VPV2BUVFRMVF1SUVFPUFBOTU5IUFpHTVZKS0tIRkdDSVFCRkxDQkI9Q0o9P0E8Ozs2Oj4y",
        "NDYpKy0gICMWFhkLCwwGBgcEBAQDAwMDAgMCAgMCAgIBAgICAQIBAQIBAQEBAQAAAQEBAAEAAAEAAADNp+qkAAAOIElEQVR42qWW",
        "CTyb+brHX2tpSms7amur9igaglpGBmntaqs1lrRSW4ral9KITimllAnBoNZYimpoLKUap5TYiX1nkFprrt7JmTk5LzN37j3nzjln",
        "Pvc+n08+ed//m+f7/J7n/zxv/gDr/2nAv3j2VxYTtJ/+LwDQ78cj5n/dHB39CGKYfxgAOvxycXCwv7uzd/Db+h8DnHjv7+/tbs/2",
        "9nZS2rpoMyufdvcPDvb+kAImGGZ/u86v6gH+fmB40nevcjPCw8PC8B0zm7RPh1++/PXfAMDou92uFhaufkH5JTklZHJBQQMho7yt",
        "rQFXShvb/r08gL8Pv1vnaHH7tp9f4GNyTlrDq9wCcvnz5+Vv2yrayvPaO+d3DlhH/xwAwr+3s3B19QuJCE7ILCjPb8gjl7e1N7c3",
        "N7RmZL1ub20n55yo+CeAL6y9qq/tboPxg4MjU+MekyllxNwCSnvra9C3tay1g1JB6UhN3Dz4D+bvAo5YO36ut/0S41LScAkJmU/y",
        "C9qbia8or4mN7a2NZe3tb0rSn5VTKOTAT2Co3wH8yNoNuu0Xdj84LTUtL+vxt99m5jW+aaJQXhMob1obWtvbWwtSIoKCyyn5bTtH",
        "zP8NOGLtPrz/zf2wkMj07IJWYkZ2bm4WkVha0vq6tKm5GXRvbW7JCYoITS/PwQXN/PwT8x8ATNbeQ79nCRH3ExITMxua3+Rl5Bbk",
        "ZJWVERvB7EuaWtqbX1M6yHERUZF5cQmZgev/qID50/47VxBwPzQxO5nyuuDtq5SM58S8xrLG1rbGspaW5ubG15T29pywsJCnCZFx",
        "qTmb+38POGLNglufnhYWl5Jf0lpCfEvOSs4kNDY0NLc2V5S2VeSD1SSXpUXh8WGhqckJ2Sn5u791FHBSwM3bkRFxqU/w3zxOa2kh",
        "lpeWfvc8tyHr24bGsoZSIiW/oqmFXJKTio9KjApJfoJPJgeu//A/AGABgnBxeHzU44SUlJKWxgpCWklWVl5Zbm4ugUAsKyvJIzc3",
        "lZWUJOOf4CIjwzKfJGZH3v9NwjHgP0eDUxLT8QkJcSmEpqaKipKStOdZhDIwA8LznLKmigKwE/KaSqIi8Ak4fGjYk+zkxEDa/q8E",
        "APw+6AgnpCQ/iktOSCOWVhAby8uycom5DXl5ZYQ0YlNLS0EFWNDvkiLDopIznoT4haQ+DnsYsfcb4AtrJzEnOxOfmJiW/JyQVUIg",
        "FrxpJJSCURsb8ghlFeQm4qvXBXkFoQ/iUlMTEnB+D56BqKDd/1bw82hkfjoeHx6ShEtLS0oiEJsbCElJeYSkrCwiISMJh8NlFJBz",
        "chIik7NTIhPSaVW0/o6QwNHDXwFM1mZEeXr6o0dROFx4RklWEi4cV9HZP78O2sr68vLK7Dyti5KSGng/El+QFhlc3uvX2z9GewCW",
        "8csvCvY6nzzNTsU/SklMDARnub1rYnlzdmysv6urq6Ozo7O/f2J++dMmuPAiODQ1J7St6t5Q1ejyRNC7A+YvgM3SltzvsuPiEsNB",
        "//iV5Rlaf2dSVlJyUkYSoZzc0ZaflJTS0VnSNQY+6UhPzO+98/GOa9X6cuAO2EAg4GCF8DaXXJCaEEymzcyMdQQGBmc0ULJw4eG4",
        "tndVoMW/SEzB4XKSwtN7Z+ZnJ/p7P87GW1jcWx+bP2D9DAJ+nkiiZD8OD++cWaaRcYGB+ISoF1W9vRMzM5ur22sL05PDs7OjtP72",
        "tPScuPDUp50zE2MTH11vWty7N3/SCsBeV+aTkA7azHwvLjgwJDDwWf/M6trawsb44nZdT09fTw+prq9nbW5lbqLzXRv5m6dRlN7Z",
        "sXf3LCziP560ArD99nH2xCztRVTow8iu0Zn1la3J4aHu+o26uY26vuq6Wiwmlj4wvNAzubi4NNv1LOjRs9CnYzP971xvf/x0AtgJ",
        "blumRUWERFVNfr+zyNjoHqrr7qsbZ3QvMeq6q2tq79q6Va4WbXR3f+gbHJ/8NN/2MPQBvn+2kxY/s/nzcRG3e9e7giMevltZnVpb",
        "7d5amuyJIf35w8JS9yKjurqaFGOub41meAwP/rlnsK+7dnX74+xox8OwzpXO3q1PPxwDtmbbgh7Q5temB7sZk5OTQ0vVXoWFq/Th",
        "7rmtyuLCWDRSG268EOBNL66vjq+s7aZPDg2trNBCH9D6ez99PgYsZz4d/TQ3UldXvbFUP1fXveSub3t3wWakeHEjxssf7W5+Da5I",
        "qrk+gI3F2jt5+YwsTA+RxpfWe/2WR5/tg/sIJNLWh7dIw931H5YqPwwX9w0Y6V+Fr8q9rJ0aRyNdMOibGnCoZ41ZHwmNsTMyd4yf",
        "6xmuK64eGV4Omh89HihgfuuO62L1SHc9Y7JuujYG66hmoHZzjc0z5n0tWsXAywmhcVXFJdojYADtYfI1Euk+PR7TM1Q9ZDG5/WL9",
        "4KSIda7xG3UjleMb1Uvjhc7utjBDZQwVQLvUYj3Urukb6qipqVp7eju8R9tr6xnqWZEWawcn34/frOvemjnuJGB90jV+tWeqeK6+",
        "em6apONsqYZQqgwA3Jx8UBiYlg5MTRmqct3ZphJjp2+op4cwshoefB9fM2lRNz48uw+egoDvi/0XiocHBxaiSdN0eyU3c0U4tMcG",
        "cEbHoAK0tBD6KspKykbO8tS7hfYwhLauriqK7hOLnbt3p2ry5I8W2BsaLiSN+9CpAYUbsVA4BuNebEm/AdhE+zr5IPX0DLSgysqm",
        "voAnBklVU9fXVtfQLvb3x8Yuet3ZOXknAdsbxajKSlsqtog+6GS5RK2xN4FOXQWuFHo6o2z1TQ3gqlBlA092yzUMg2Sup6Ghp1JZ",
        "6RXg47U0xPjp+KwAkOIHbLEop/eYwWmSfayHHFpFT2VJk00uAOVtjtG5oQ9XNrY38OCA2HhgGUVOGrq6GthVd2zNh8G+X18o97Be",
        "2jHmhWgrh9hoJ38FLjeEIXT6Oienh2cMrPKavg5cCVVp68B+St7XnOoGM1DX03fYwPhQ/akOu8wTBX3TtlZY3RgjpBWJhHbm57Lx",
        "UIeu+rBxWHvEKt5CKetrQWNHvK9wSZ0JcPS/awl1NNXQrox1Nrvm7xN9ctwBdlAwtLlLjC7SaQEda8wloFCorVY9wMal4OYmLR9w",
        "E6YLfdkTIMsrx+GG8bUuUqpHq2i7VJoaGJkPOO4cEwCGnomDeowTTMdyyrNIifsC4OCu5OLLJsjuSeXigJOKtWHRdB+uU+zAFRtv",
        "gRueHsUaRqYb9nCEkf/03HEOgBX6JgxRa6B2VS3ao0aOW8HhxjTdyYadl+vigCa7vP40WtGnT5PdzcPGV9FTlv1WTLUJQmPkrhoC",
        "aTo3cDILt16aG9oWwuBwNWplNNvVHdYh8zP9FhvvaS45TR4BOc1pdD1dXmEHzHa36BQ3eyzdSUOlkOplpI61XaXuMZnAUj1Szwur",
        "oqcFezk15cPYP/p8+IXFgJziFeTllhUV4nRYi7nB4V3k8xmcnO0db81tF4QSagNlAkN7oRZACcC2v9E1zF1VDdg1rxGGsuxxYY4O",
        "DxS5pfgERUX4+aSBqy9Pi/IAnqzPxxnvwhf8TaC2cxgjhBVV8SX4Y2AgRv9atJeWxjV9b6WrAMc26/D4mG7MJct//jy/iLiQGI+3",
        "PI8MexHr8PDg4DCau8fxFtT0JRpprk91UthiHQF2Pk6wGpSGjiGyUI5Lkn3tGHDE1OS4LCHMJyQhISXFA5HmlWbzABcPf2C5sdff",
        "tFPRHichzQ3d6xX19piAv50VomdDG4H4OkAGIsbm/JdD8MC/r8wlKc5/RkBUVOK8KOQ0nxib99EB6y+sfSUekrYGDEof0EOam7y3",
        "k3dnArHm5kbF9S5qOoYvZXh5ueT3jw4PWbsyoqLConwCZ0SlzgsI8vFJsNuwPh9+Zu7KyRWqq2uokPrMDcxNsIU31daAQiMrI2r1",
        "gIa6AVXhFESMY4QFbmQ0h4yUlBAEAhEVPy8qCBGQPC2/cTw5vhwKJBgM3MdCewN9Q/sRtKMdgDW0RsbenepRNYhW4JGQhHDW7NCN",
        "OST5pMT5hAUhgoICAgLgR/w8t/Uaw4P7vBLdSENddcrZEunioFzpXn8PsLayNfZ3sRpXM/A8f1kEIg7hhHBxSEqKSclIiEEEJUX4",
        "hUT4BcQuy4hzcp/mkuXWHIbqwqwGfKxgLijFgPFiFGDmYIuwLlTF2KhHC0vx8ohckJaQlpGESEgICYPSJcWlzp07JywtJiIoJysn",
        "J8dWFAPV1VdH+5jCHN9fcVvc2QXMzOysjZAOlWvQaMUzPHwXxAQuiItcOAuqlxbglZTkB/3PXbxw8dJFMRFZSS6b94YmCCOTu/UO",
        "ao4LqtbD+yzAEu1goKdrip1jrBZ5ywjw8fOLSUqIC/HxCkkKQMQug+5nz128BNpFeW5ut0Gql7Yh0sTOx0PVdgNhPL7PBGz7LA11",
        "r5kgYYzdIgUp4bMikmLC4tJiwgJnIRCxCxISfwIFyF4CEX/yJQ1sbPVgkLqOtii0OxS1Zqa2DXaiWaUZEoGwvuHxcmvqCs8FYTEh",
        "fmEJMcEL0iJ8gtIg4JKsrCznKVCBrJwq3JYR6+ighXFCubmouk9ZKjNYh0BRjZmWls6N684Y6tSIArcEPz+/sKQQhOuUtJikpJT0",
        "GU7QbIyPCZd42RWmdcw8TH3t0U63tLHTZkr1oILtaSO4luZX1218fekeRTzcwmeFRUXEea4o8XBy8sjIKRrDv5p6r8h76aLIZaFT",
        "9Bq4sY89xtzHGaXXs2oILQQB42vWcDhc8/qNWOcRZxtfOWGh81IiUrxX6XMkz1tffeVg7RQQzQYKuHiRR3FgF21m4IC21QlwcDH9",
        "sIpUprIO/wZwkVCHklzduwAAAABJRU5ErkJggg==",
    ],
]


def _icon_pixmap(size=64):
    """共作の印アイコンをランダムで1つ返す（読み込めなければ空）"""
    pix = QtGui.QPixmap()
    if not ICON_SET_PARTS:
        return pix
    try:
        pix.loadFromData(base64.b64decode("".join(random.choice(ICON_SET_PARTS))))
        if size:
            pix = pix.scaled(size, size, QtCore.Qt.KeepAspectRatio,
                             QtCore.Qt.SmoothTransformation)
    except Exception:
        pass
    return pix


def _short_name(long_path):
    """ロングパス |a|b|c から c を返す"""
    if not long_path:
        return u""
    return long_path.split("|")[-1]


def _deformer_select_target(dnode, dtype):
    """デフォマ行をクリックした時に選ぶ物を返す (v12)。

    ベンド等のノンリニアやクラスタには「ハンドル」という
    トランスフォームが別にあり、それがアウトライナーで選べる物。
    デフォマのノード自身を選んでもアウトライナーには出てこないので、
    ハンドルがあればハンドルを選ぶ。無い物 (スキンや
    ブレンドシェイプ) はノード自身を選ぶ。
    """
    base = _short_name(dnode)
    # お約束の名前: <デフォマ名>Handle (bend1 -> bend1Handle 等)
    try:
        if cmds.objExists(base + "Handle"):
            return base + "Handle"
    except Exception:
        pass
    # つながっているトランスフォームから Handle で終わる物を探す
    try:
        srcs = cmds.listConnections(
            dnode, source=True, destination=False, type="transform") or []
    except Exception:
        srcs = []
    for s in srcs:
        if _short_name(s).endswith("Handle"):
            return s
    # ラティス (ffd) の相手は lattice 本体
    if dtype == "ffd":
        for s in srcs:
            if _short_name(s).startswith("lattice"):
                return s
    return dnode


def _dedupe_names(names):
    """順番を保ったまま、同じ名前の重複を取り除く (v2で追加)。

    listConnections は「つながっている属性の数だけ」同じ物を返すので
    (ペアレントコンストレインなら位置・回転・行列などで何個も)、
    そのままだと pCube1, pCube1, pCube1... と同じ名前が並んでしまう。
    """
    seen = set()
    out = []
    for n in names or []:
        if n not in seen:
            seen.add(n)
            out.append(n)
    return out


def _constraint_targets(constraint_node, ctype):
    """コンストレインが狙っている物（ドライバー側）の一覧を返す"""
    targets = []
    fn = getattr(cmds, ctype, None)
    if fn is not None:
        try:
            targets = fn(constraint_node, query=True, targetList=True) or []
        except Exception:
            targets = []
    if not targets:
        try:
            targets = cmds.listConnections(
                constraint_node, source=True, destination=False,
                type="transform") or []
        except Exception:
            targets = []
    return _dedupe_names(targets)


def _constraint_driven(constraint_node):
    """コンストレインが動かしている物の一覧を返す"""
    driven = []
    try:
        driven = cmds.listConnections(
            constraint_node, source=False, destination=True,
            type="transform") or []
    except Exception:
        driven = []
    return _dedupe_names(driven)


def collect_relationships(node):
    """選択した物の関係を集める（UI と切り離した本体）

    戻り値: dict
      selected   : ロングパス
      parents    : [ロングパス, ...]（近い親からルートの順）
      children   : [(ロングパス, 深さ), ...]（子孫全部。深さは選択物が 0）
      constrained_by : [{constraint, type, drivers:[ロングパス]}]
      constraining   : [{constraint, type, driven:[ロングパス]}]
    """
    result = {
        "selected": node,
        "parents": [],
        "children": [],
        "constrained_by": [],
        "constraining": [],
        "deformers": [],
    }
    if not node or not cmds.objExists(node):
        return result

    # 親のチェーン（近い順にたどる）
    seen = set()
    current = node
    while True:
        parents = cmds.listRelatives(current, parent=True, fullPath=True) or []
        if not parents:
            break
        parent = parents[0]
        if parent in seen:
            break
        seen.add(parent)
        result["parents"].append(parent)
        current = parent

    # 子（子孫全部）
    base_depth = len([p for p in node.split("|") if p])
    descendants = cmds.listRelatives(
        node, allDescendents=True, fullPath=True, type="transform") or []
    for child in descendants:
        # コンストレインのノード自身は子に出さない (v9)。
        # Maya はコンストレインを「動かされる物」の下にぶら下げるので
        # アウトライナーでは確かに子に見えるが、この窓では下の
        # コンストレイン欄に出るので、子の欄に出すと二重で紛らわしい。
        try:
            if cmds.nodeType(child) in CONSTRAINT_TYPES:
                continue
        except Exception:
            pass
        depth = len([p for p in child.split("|") if p]) - base_depth
        result["children"].append((child, depth))
    # Maya の allDescendents は深い物から返ってくるので、そのままだと
    # 孫が親より上に並ぶ (v8)。深さの浅い順に並べ替えて、
    # アウトライナーと同じ「親が上、子が下」の読み方にする。
    # sort は安定ソートなので、同じ深さ同士の順番は保たれる。
    result["children"].sort(key=lambda cd: cd[1])

    # コンストレイン: されている側と、している側 (v6で判断方法を変更)
    # 接続の向きだけで判断すると、ジオメトリ等では「動かされる側」の
    # 行列もコンストレインへ入っていくため、同じコンストレインが
    # 両側に出て「pCube1 を動かしているのは pSphere1」と
    # 「pCube1 が動かしているのは pCube1_geometryConstraint1」の
    # ような矛盾した文になっていた。
    # v6 では、集めたコンストレイン自身のデータ (狙っている物と
    # 動かしている物) を見て、選択中の物がどちら側かで振り分ける。
    node_short = _short_name(node)
    seen_c = set()
    for ctype in CONSTRAINT_TYPES:
        candidates = []
        for kw in ({"source": True, "destination": False},
                   {"source": False, "destination": True}):
            try:
                found = cmds.listConnections(node, type=ctype, **kw) or []
            except Exception:
                found = []
            for c in found:
                if c not in candidates:
                    candidates.append(c)
        for cnode in candidates:
            if cnode in seen_c:
                continue
            seen_c.add(cnode)
            cnode_short = _short_name(cnode)
            targets = _constraint_targets(cnode, ctype)
            driven = _constraint_driven(cnode)
            target_names = set(_short_name(t) for t in targets)
            driven_names = set(_short_name(d) for d in driven)
            if node_short in driven_names:
                drivers = [t for t in targets
                           if _short_name(t) not in (node_short, cnode_short)]
                result["constrained_by"].append({
                    "constraint": cnode, "type": ctype, "drivers": drivers,
                })
            elif node_short in target_names:
                driven_out = [d for d in driven
                              if _short_name(d) not in (node_short, cnode_short)]
                result["constraining"].append({
                    "constraint": cnode, "type": ctype, "driven": driven_out,
                })
    # デフォマ (v10で追加): 選択した物の形を変形させている物。
    # シェイプのヒストリから、デフォマ系のノードだけ拾う。
    shapes = cmds.listRelatives(node, shapes=True, fullPath=True) or []
    if not shapes and cmds.nodeType(node) in (
            "mesh", "nurbsSurface", "nurbsCurve", "lattice"):
        shapes = [node]
    seen_d = set()
    for shape in shapes:
        try:
            history = cmds.listHistory(shape, pruneDagObjects=True) or []
        except Exception:
            history = []
        for h in history:
            if h in seen_d:
                continue
            try:
                inherited = cmds.nodeType(h, inherited=True) or []
            except Exception:
                inherited = []
            if "geometryFilter" in inherited or \
                    "weightGeometryFilter" in inherited:
                seen_d.add(h)
                result["deformers"].append((h, cmds.nodeType(h)))
    return result


def _maya_main_window():
    ptr = omui.MQtUtil.mainWindow()
    return wrapInstance(int(ptr), QtWidgets.QWidget) if ptr else None


def _pill_style(bg, color, border, radius=14):
    """丸いボタンのスタイル（文字色は必ず指定する）"""
    return (
        "QPushButton {{ background-color: {0}; color: {1};"
        " border: 2px solid {2}; border-radius: {3}px;"
        " padding: 8px 16px; font-weight: bold; }}"
        "QPushButton:hover {{ border-color: {1}; }}"
    ).format(bg, color, border, radius)


_HEADING_STYLE = (
    "QLabel {{ background-color: #8a5a12; color: #ffffff;"
    " font-weight: bold; padding: 6px 10px; }}"
)


_WINDOW_BASES = (MayaQWidgetDockableMixin, QtWidgets.QDialog) if DOCKABLE else (QtWidgets.QDialog,)


class RelationshipViewerWindow(*_WINDOW_BASES):

    def __init__(self, parent=None):
        if DOCKABLE:
            super(RelationshipViewerWindow, self).__init__(parent=None)
        else:
            super(RelationshipViewerWindow, self).__init__(
                parent=parent or _maya_main_window())
        self.setObjectName(WINDOW_OBJECT_NAME)
        self.lang = "jp"
        self._sel_job = None
        self._current_node = None
        self._build_ui()
        self._apply_language()
        # 起動直後にそのまま読み取りを始めると、窓が出る前に固まって
        # 見える。まず窓を出してから読み取る (v3)。
        QtCore.QTimer.singleShot(0, self.refresh)
        self._start_selection_watch()

    # ------------------------------------------------------------------
    # UI 構築
    # ------------------------------------------------------------------
    def _build_ui(self):
        self.setMinimumSize(340, 560)
        self.resize(380, 640)
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(8)

        self.icon_label = QtWidgets.QLabel()
        self.icon_label.setAlignment(QtCore.Qt.AlignCenter)
        pix = _icon_pixmap(64)
        if not pix.isNull():
            self.icon_label.setPixmap(pix)
        layout.addWidget(self.icon_label)

        self.title_label = QtWidgets.QLabel()
        self.title_label.setAlignment(QtCore.Qt.AlignCenter)
        self.title_label.setStyleSheet(
            "QLabel { font-size: 17px; font-weight: bold; }")
        layout.addWidget(self.title_label)

        self.subtitle_label = QtWidgets.QLabel()
        self.subtitle_label.setAlignment(QtCore.Qt.AlignCenter)
        self.subtitle_label.setWordWrap(True)
        layout.addWidget(self.subtitle_label)

        self.lang_btn = QtWidgets.QPushButton()
        self.lang_btn.setStyleSheet(_pill_style("#3a3a3a", "#ffffff", "#777777"))
        self.lang_btn.clicked.connect(self.toggle_language)
        layout.addWidget(self.lang_btn)

        self.selected_label = QtWidgets.QLabel()
        self.selected_label.setWordWrap(True)
        self.selected_label.setStyleSheet(
            "QLabel { font-size: 14px; font-weight: bold; padding: 4px 2px; }")
        layout.addWidget(self.selected_label)

        self.parents_title = QtWidgets.QLabel()
        self.parents_title.setStyleSheet(_HEADING_STYLE)
        layout.addWidget(self.parents_title)
        self.parents_list = QtWidgets.QListWidget()
        self.parents_list.setMaximumHeight(130)
        self.parents_list.itemClicked.connect(self._on_item_clicked)
        layout.addWidget(self.parents_list)

        self.children_title = QtWidgets.QLabel()
        self.children_title.setStyleSheet(_HEADING_STYLE)
        layout.addWidget(self.children_title)
        self.children_list = QtWidgets.QListWidget()
        self.children_list.itemClicked.connect(self._on_item_clicked)
        layout.addWidget(self.children_list)

        self.constraints_title = QtWidgets.QLabel()
        self.constraints_title.setStyleSheet(_HEADING_STYLE)
        layout.addWidget(self.constraints_title)
        self.constraints_list = QtWidgets.QListWidget()
        self.constraints_list.itemClicked.connect(self._on_item_clicked)
        self.constraints_list.itemDoubleClicked.connect(
            self._on_constraint_double_clicked)
        layout.addWidget(self.constraints_list)

        self.deformers_title = QtWidgets.QLabel()
        self.deformers_title.setStyleSheet(_HEADING_STYLE)
        layout.addWidget(self.deformers_title)
        self.deformers_list = QtWidgets.QListWidget()
        self.deformers_list.itemClicked.connect(self._on_item_clicked)
        layout.addWidget(self.deformers_list)

        self.hint_label = QtWidgets.QLabel()
        self.hint_label.setWordWrap(True)
        layout.addWidget(self.hint_label)

        self.refresh_btn = QtWidgets.QPushButton()
        self.refresh_btn.setStyleSheet(_pill_style("#24506e", "#ffffff", "#5b93b8"))
        self.refresh_btn.clicked.connect(self.refresh)
        layout.addWidget(self.refresh_btn)

        self.status_label = QtWidgets.QLabel()
        self.status_label.setWordWrap(True)
        layout.addWidget(self.status_label)

    # ------------------------------------------------------------------
    # 言語
    # ------------------------------------------------------------------
    def _t(self, key):
        return STRINGS[self.lang][key]

    def toggle_language(self):
        self.lang = "en" if self.lang == "jp" else "jp"
        self._apply_language()
        self.refresh()

    def _apply_language(self):
        self.setWindowTitle(self._t("title"))
        self.title_label.setText(self._t("title"))
        self.subtitle_label.setText(self._t("subtitle"))
        self.lang_btn.setText(self._t("lang_btn"))
        self.parents_title.setText(self._t("parents_title"))
        self.children_title.setText(self._t("children_title"))
        self.constraints_title.setText(self._t("constraints_title"))
        self.deformers_title.setText(self._t("deformers_title"))
        self.hint_label.setText(self._t("hint"))
        self.refresh_btn.setText(self._t("refresh_btn"))

    def _ctype_label(self, ctype):
        pair = CONSTRAINT_LABELS_SHORT.get(ctype, (ctype, ctype))
        return pair[0] if self.lang == "jp" else pair[1]

    def _row_text(self, key, label, names, node_name):
        """行の文を組み立てる (v5)。

        str.format は、文と渡す中身の数が食い違うと IndexError で
        落ちる (v4 の実機エラー)。置換方式なら食い違っても落ちない。
        """
        text = self._t(key)
        text = text.replace("{0}", label)
        text = text.replace("{1}", names)
        text = text.replace("{2}", node_name)
        return text

    # ------------------------------------------------------------------
    # 表示の更新
    # ------------------------------------------------------------------
    def _start_selection_watch(self):
        try:
            self._sel_job = cmds.scriptJob(
                event=["SelectionChanged", self._on_selection_changed])
        except Exception:
            self._sel_job = None

    def _stop_selection_watch(self):
        if self._sel_job is not None:
            try:
                if cmds.scriptJob(exists=self._sel_job):
                    cmds.scriptJob(kill=self._sel_job, force=True)
            except Exception:
                pass
            self._sel_job = None

    def _on_selection_changed(self):
        self.refresh()

    def closeEvent(self, event):
        self._stop_selection_watch()
        super(RelationshipViewerWindow, self).closeEvent(event)

    def refresh(self):
        selection = cmds.ls(selection=True, type="transform", long=True) or []
        if not selection:
            self._current_node = None
            self.selected_label.setText(self._t("selected_none"))
            self._fill_list(self.parents_list, [])
            self._fill_list(self.children_list, [])
            self._fill_list(self.constraints_list, [])
            self._fill_list(self.deformers_list, [])
            self.status_label.setText(self._t("status_ready"))
            return

        node = selection[0]
        self._current_node = node
        rel = collect_relationships(node)
        self.selected_label.setText(
            self._t("selected_label").format(_short_name(node)))

        parent_items = []
        # 一番上の親から表示する (アウトライナーと同じ読み方。v7)。
        # データは近い順 [pCube1, pSphere1] なので、逆順にして
        # 上ほど上の階層、選んだ物に近いほど字下げする。
        for depth, parent in enumerate(reversed(rel["parents"])):
            text = u"  " * depth + _short_name(parent)
            parent_items.append((text, parent, None))
        self._fill_list(self.parents_list, parent_items)

        child_items = []
        for child, depth in rel["children"]:
            text = u"  " * max(0, depth - 1) + _short_name(child)
            child_items.append((text, child, None))
        self._fill_list(self.children_list, child_items)

        constraint_items = []
        for entry in rel["constrained_by"]:
            drivers = u", ".join(_short_name(d) for d in entry["drivers"])
            if not drivers:
                drivers = u"?"
            text = self._row_text(
                "constrained_by", self._ctype_label(entry["type"]),
                drivers, _short_name(node))
            target = entry["drivers"][0] if entry["drivers"] else None
            constraint_items.append((text, target, entry["constraint"]))
        for entry in rel["constraining"]:
            driven = u", ".join(_short_name(d) for d in entry["driven"])
            if not driven:
                driven = u"?"
            text = self._row_text(
                "constraining", self._ctype_label(entry["type"]),
                driven, _short_name(node))
            target = entry["driven"][0] if entry["driven"] else None
            constraint_items.append((text, target, entry["constraint"]))
        self._fill_list(self.constraints_list, constraint_items)

        deformer_items = []
        for dnode, dtype in rel["deformers"]:
            pair = DEFORMER_LABELS.get(dtype, (dtype, dtype))
            label = pair[0] if self.lang == "jp" else pair[1]
            text = u"{0}（{1}）".format(_short_name(dnode), label)
            deformer_items.append(
                (text, _deformer_select_target(dnode, dtype), None))
        self._fill_list(self.deformers_list, deformer_items)

        status = self._t("status_showing").format(_short_name(node))
        if len(selection) > 1:
            status += u"\n" + self._t("status_multi").format(len(selection))
        self.status_label.setText(status)

    def _fill_list(self, list_widget, items):
        """items: [(表示文字, 選択する物 or None, コンストレイン or None)]"""
        list_widget.clear()
        if not items:
            item = QtWidgets.QListWidgetItem(self._t("none"))
            item.setFlags(QtCore.Qt.NoItemFlags)
            list_widget.addItem(item)
            return
        for text, target, constraint_node in items:
            item = QtWidgets.QListWidgetItem(text)
            if target:
                item.setData(QtCore.Qt.UserRole, target)
            if constraint_node:
                item.setData(QtCore.Qt.UserRole + 1, constraint_node)
            list_widget.addItem(item)

    # ------------------------------------------------------------------
    # 一覧のクリック
    # ------------------------------------------------------------------
    def _on_item_clicked(self, item):
        target = item.data(QtCore.Qt.UserRole)
        if not target:
            return
        if not cmds.objExists(target):
            self.status_label.setText(self._t("deleted"))
            return
        cmds.select(target, replace=True)
        self.status_label.setText(
            self._t("status_selected").format(_short_name(target)))

    def _on_constraint_double_clicked(self, item):
        cnode = item.data(QtCore.Qt.UserRole + 1)
        if not cnode:
            return
        if not cmds.objExists(cnode):
            self.status_label.setText(self._t("deleted"))
            return
        cmds.select(cnode, replace=True)
        self.status_label.setText(
            self._t("status_constraint_selected").format(_short_name(cnode)))


_window_instance = None


def _cleanup_old_viewers():
    """旧バージョンの残骸を全部掃除する (v11)。

    窓を閉じても、選択の自動更新 (scriptJob) やドックが Maya の
    メモリに残ることがある。旧コードが残ったまま新しいバージョンを
    貼ると、共有の文字列と混ざって
    「IndexError: Replacement index 2 out of range」のような
    エラーが、シーンを変えても出続ける。
    起動時に scriptJob・窓・ドックをまとめて消して防ぐ。
    """
    # 1) 自動更新の scriptJob (コマンドに窓の名前が入っている物だけ)
    try:
        for line in cmds.scriptJob(listJobs=True) or []:
            if "elationshipViewer" in line:
                try:
                    num = int(line.split(":")[0].strip())
                    cmds.scriptJob(kill=num, force=True)
                except Exception:
                    pass
    except Exception:
        pass
    # 2) 窓 (フローティング)
    app = QtWidgets.QApplication.instance()
    if app:
        for w in app.topLevelWidgets():
            if w.objectName().startswith("MajimeruRelationshipViewer"):
                try:
                    w._stop_selection_watch()
                except Exception:
                    pass
                w.close()
                w.deleteLater()
    # 3) ドック (workspaceControl)
    # lsUI では拾えないことがあるので、Qt の全ウィジェット走査と
    # バージョン番号からの名前候補も合わせて消す (v13)。
    # 残っていると次の起動で「オブジェクト名が固有ではありません」
    # エラーになる。
    names = set()
    try:
        for ui in cmds.lsUI(controls=True) or []:
            if "MajimeruRelationshipViewer" in ui:
                names.add(ui)
    except Exception:
        pass
    if app:
        try:
            for w in app.allWidgets():
                on = w.objectName()
                if ("MajimeruRelationshipViewer" in on
                        and "WorkspaceControl" in on):
                    names.add(on)
        except Exception:
            pass
    for n in range(1, 100):
        names.add(
            "MajimeruRelationshipViewerV{}WindowWorkspaceControl".format(n))
    for name in names:
        try:
            if cmds.workspaceControl(name, exists=True):
                cmds.deleteUI(name, control=True)
        except Exception:
            pass


def show_ui():
    """前の窓を消してから開く"""
    global _window_instance
    _cleanup_old_viewers()

    if DOCKABLE:
        window = RelationshipViewerWindow()
        window.show(dockable=True, floating=True, area="right")
    else:
        window = RelationshipViewerWindow(parent=_maya_main_window())
        window.show()
    window.raise_()
    window.activateWindow()
    _window_instance = window
    return window


def onMayaDroppedPythonFile(*args, **kwargs):
    """Maya の画面にファイルを落とした時に呼ばれる。窓を開く。"""
    show_ui()


if __name__ == "__main__":
    show_ui()
