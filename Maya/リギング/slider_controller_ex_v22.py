# ============================================================
# ##     ##    ###          ## #### ##     ## ######## ########  ##     ##
# ###   ###   ## ##         ##  ##  ###   ### ##       ##     ## ##     ##
# #### ####  ##   ##        ##  ##  #### #### ##       ##     ## ##     ##
# ## ### ## ##     ##       ##  ##  ## ### ## ######   ########  ##     ##
# ##     ## ######### ##    ##  ##  ##     ## ##       ##   ##   ##     ##
# ##     ## ##     ## ##    ##  ##  ##     ## ##       ##    ##  ##     ##
# ##     ## ##     ## ## ######  #### ##     ## ######## ##     ##  #######
#
#  Tool    : スライダーコントローラとEX連携 v22
#  Author  : majimeru + とびうおぴょんぴょん
#  What    : Maya Python tool
#            v2: 「アトリビュート追加など」から、選択オブジェクトへの
#                アトリビュート追加・削除のセクションを統合した。
#            v3: 枠（_boxTemplate）の移動ロックを解除。作った直後に
#                スライダー全体を好きな場所へ動かせるようにした。
#            v4: 窓の中に注釈を追加（移動は親のカーブだけ選ぶ）。
#            v5: 注釈を作成ボタンの下から上へ移動（押す前に目に入る）。
#            v6: 各セクションの見出しを大きく・色つきにした。
#            v7: 3つのセクションに枠線を付けて、3つに分かれて
#                見えるようにした。
#            v8: 枠線が実機で見えなかったため、borderVisible で
#                はっきり表示される枠線に変更した。
#            v9: セクション2の説明文を削除した。
#            v10: セクションの順番を入れ替えた（1生成→2EX連携→
#                 3アトリビュート追加・削除）。
#            v11: borderStyle を削除（実機Mayaで未サポート警告が
#                 出たため）。枠線は borderVisible のみにする。
#            v12: 構造をグループ方式に変更。枠カーブの直下にツマミを
#                 入れるのをやめ、グループ（名前_grp）の下に枠・
#                 ツマミ・文字を並べた。ツマミを選んでも枠が一緒に
#                 選択されなくなった。全体の移動はグループで。
#            v13: 四角い枠だけはロックした（うっかり動かさない
#                 ため）。全体の移動はグループ、ツマミは今まで通り。
#            v14: 同じ名前で2個目を作ると円が出なかった問題への
#                 対策。名前が既にあれば _2, _3 と自動で番号を
#                 付けて、部品の名前かぶりを防ぐようにした。
#            v15: アトリビュート削除を「名前を打つ」方式から
#                 「リストから選ぶ」方式に変更した。
#            v16: ボタン名を働きが分かる名前に変更した。
#            v17: 計算式の driver を消してしまう事故への対策。
#                 説明文＋よく使う計算式ボタン（押すと式が入る）を
#                 追加し、driver が無い式で実行しようとすると
#                 確認ダイアログで止めるようにした。
#            v18: ツマミ（丸）の名前をアウトライナーで変えたら、
#                 横の名前ラベルも新しい名前で作り直すようにした。
#            v19: ラベルの位置決めを直した（v18では右にずれていた）。
#                 グループ内に仮の目印を置いて位置合わせする方式に
#                 変更し、スライダーの真下に来るようにした。
#            v20: 説明文を正確にした。driver はスライダーで動かす
#                 時に消さないもので、frame だけの式なら消してよい。
#            v21: 関数の例ボタンを追加した（sin / noise / rand /
#                 min / max）。押すと使える形の式がそのまま入る。
#            v22: min / max ボタンをやめた。min・max は rand の
#                 カッコの中に入れるもの（rand(最小, 最大)）なので、
#                 rand(0, 10) のボタンに変えた。
#  YouTube : https://www.youtube.com/@3DCGいろいろ
#  License : GPL-3.0 - free to use, modify and share.
#            Keep this note when you share it.
# ============================================================

import maya.cmds as cmds

try:
    from maya.api import OpenMaya as _om
except Exception:
    _om = None

_NAME_CALLBACKS = []


def _make_label(grp, text_str, color_idx):
    """名前ラベル（文字カーブ）を作ってグループに入れる。ラベルのノード名を返す。"""
    text_curves = cmds.textCurves(ch=0, f="Arial|h-11|w400|c0", t=text_str)[0]
    label = cmds.rename(text_curves, text_str + "_label")
    cmds.parent(label, grp)
    cmds.xform(label, cp=True)
    # グループの原点に仮の目印を置き、ラベルの中心をそこへ合わせてから真下へずらす
    loc = cmds.spaceLocator(name="mg_label_pos_tmp")[0]
    cmds.parent(loc, grp)
    cmds.setAttr((loc + ".t"), 0, 0, 0)
    temp_c = cmds.pointConstraint(loc, label)
    cmds.delete(temp_c)
    cmds.delete(loc)
    cmds.setAttr((label + ".s"), 0.2, 0.2, 0.2)
    cur_ty = cmds.getAttr(label + ".ty")
    cmds.setAttr((label + ".ty"), cur_ty - 0.4)
    all_t = cmds.listRelatives(label, allDescendents=True, type="transform", fullPath=True) or []
    all_t.append(label)
    for t_tr in all_t:
        t_shs = cmds.listRelatives(t_tr, shapes=True, fullPath=True) or []
        for t_s in t_shs:
            cmds.setAttr((t_s + ".overrideEnabled"), 1)
            cmds.setAttr((t_s + ".overrideDisplayType"), 0)
            cmds.setAttr((t_s + ".overrideColor"), color_idx)
        for attr in ["tx", "ty", "tz", "rx", "ry", "rz", "sx", "sy", "sz"]:
            if cmds.attributeQuery(attr, node=t_tr, exists=True):
                cmds.setAttr((t_tr + "." + attr), lock=True)
    return label


def _rebuild_label(ctrl_name):
    """ツマミの名前変更に合わせて、ラベルを新しい名前で作り直す。"""
    try:
        parents = cmds.listRelatives(ctrl_name, parent=True) or []
        if not parents:
            return
        grp = parents[0]
        if not grp.endswith("_grp"):
            return
        siblings = cmds.listRelatives(grp, children=True) or []
        labels = [s for s in siblings if s.endswith("_label")]
        if not labels:
            return
        old_label = labels[0]
        if old_label == ctrl_name + "_label":
            return
        color_idx = 16
        old_shapes = cmds.listRelatives(old_label, allDescendents=True, type="nurbsCurve") or []
        if old_shapes:
            try:
                color_idx = cmds.getAttr(old_shapes[0] + ".overrideColor")
            except Exception:
                pass
        cmds.delete(old_label)
        _make_label(grp, ctrl_name, color_idx)
    except Exception:
        pass


def _on_ctrl_renamed(node, old_name, client_data):
    try:
        new_name = _om.MFnDependencyNode(node).name()
        cmds.evalDeferred(lambda: _rebuild_label(new_name), lowestPriority=True)
    except Exception:
        pass


def _watch_name(ctrl_name):
    """ツマミの名前変更を監視して、ラベルが追従するようにする。"""
    if _om is None:
        return
    try:
        sel_list = _om.MGlobal.getSelectionListByName(ctrl_name)
        node = sel_list.getDependNode(0)
        cb_id = _om.MNodeMessage.addNameChangedCallback(node, _on_ctrl_renamed)
        _NAME_CALLBACKS.append(cb_id)
    except Exception:
        pass


class MgSlimAccordionToolSuite:
    def __init__(self):
        self.win_id = "mg_slimAccordionToolSuiteWin"

        # Mayaのカラーインデックス定義 (名称とカラーID)
        self.color_map = {
            "Yellow": 17,
            "Red": 13,
            "Blue": 6,
            "Cyan": 18,
            "Green": 14,
            "Pink": 9,
            "White": 16,
            "Orange": 12,
            "Purple": 30,
            "Dark Gray": 2,
            "Light Gray": 3
        }

    def show(self):
        if cmds.window(self.win_id, exists=True):
            cmds.deleteUI(self.win_id, window=True)

        cmds.window(self.win_id, title="MG Slider & Expression Tool v22", widthHeight=(360, 560), sizeable=True)

        # 全体をスクロール可能にする
        cmds.scrollLayout(childResizable=True)
        main_layout = cmds.columnLayout(adjustableColumn=True, rowSpacing=6, columnOffset=("both", 8))

        # ====================================================
        # 1. スライダーコントローラー生成 (デフォルトで展開)
        # ====================================================
        cmds.frameLayout(
            label="1. スライダーコントローラー生成",
            collapsable=True,
            collapse=False,
            marginWidth=8,
            marginHeight=8,
            bgc=[0.25, 0.25, 0.25],
            borderVisible=True
        )
        cmds.columnLayout(adjustableColumn=True, rowSpacing=6)
        cmds.text(label="1. スライダーコントローラー生成", align="left", font="boldLabelFont", height=26, enableBackground=True, bgc=[0.55, 0.35, 0.08])

        self.type_omg = cmds.optionMenuGrp(label="タイプ", columnWidth2=(70, 220))
        for t in ["XY - Square Box", "X - Square Box", "Y - Square Box", "Border - Square Box"]:
            cmds.menuItem(label=t)

        self.name_field = cmds.textFieldGrp(label="名前", text="SliderCTRL", columnWidth2=(70, 220))

        self.color_omg = cmds.optionMenuGrp(label="つまみ色", columnWidth2=(70, 220))
        for col in self.color_map.keys():
            cmds.menuItem(label=col)
        cmds.optionMenuGrp(self.color_omg, edit=True, sl=1)

        self.box_color_omg = cmds.optionMenuGrp(label="枠色", columnWidth2=(70, 220))
        for col in self.color_map.keys():
            cmds.menuItem(label=col)
        cmds.optionMenuGrp(self.box_color_omg, edit=True, sl=10)

        self.text_color_omg = cmds.optionMenuGrp(label="文字色", columnWidth2=(70, 220))
        for col in self.color_map.keys():
            cmds.menuItem(label=col)
        cmds.optionMenuGrp(self.text_color_omg, edit=True, sl=7)

        cmds.text(label="※ 全体を移動するときは、アウトライナーで", align="left")
        cmds.text(label="　 グループ（名前_grp）を選んで動かしてね", align="left")
        cmds.separator(height=5, style="none")
        cmds.button(label="- 作成 -", height=32, bgc=[0.2, 0.4, 0.6], command=self.create_controller_cmd)

        cmds.setParent(main_layout)

        # ====================================================
        # 2. スライダー連携設定
        # ====================================================
        cmds.frameLayout(
            label="2. エクスプレッション自動連携",
            collapsable=True,
            collapse=True,
            marginWidth=8,
            marginHeight=8,
            bgc=[0.25, 0.25, 0.25],
            borderVisible=True
        )
        cmds.columnLayout(adjustableColumn=True, rowSpacing=6)
        cmds.text(label="2. エクスプレッション自動連携", align="left", font="boldLabelFont", height=26, enableBackground=True, bgc=[0.55, 0.35, 0.08])

        # 2行の解説文
        cmds.text(
            label="上のスライダーを動かせば\n選択したオブジェクトのアトリビュートが変化するエクスプレッションを自動で書きますよ",
            align="left",
            font="boldLabelFont"
        )
        cmds.separator(height=6, style="in")

        cmds.text(label="■ 駆動元 (Driver / 動かす側):", align="left")
        cmds.rowLayout(numberOfColumns=2, columnWidth2=(210, 80))
        self.driver_field = cmds.textField(text="", placeholderText="動かす側のオブジェクト")
        cmds.button(label="選択から設定", command=self.set_driver)
        cmds.setParent("..")

        cmds.rowLayout(numberOfColumns=2, columnWidth2=(210, 80))
        cmds.text(label="【駆動元アトリビュート】", align="left")
        cmds.button(label="リスト更新", command=self.update_driver_attr_list)
        cmds.setParent("..")
        self.driver_attr_list = cmds.textScrollList(numberOfRows=3, allowMultiSelection=False, height=55)

        cmds.separator(height=5, style="in")

        cmds.text(label="■ 駆動先 (Driven / 連動させる側):", align="left")
        cmds.rowLayout(numberOfColumns=2, columnWidth2=(210, 80))
        self.driven_field = cmds.textField(text="", placeholderText="連動させる側のオブジェクト")
        cmds.button(label="選択から設定", command=self.set_driven)
        cmds.setParent("..")

        cmds.rowLayout(numberOfColumns=2, columnWidth2=(210, 80))
        cmds.text(label="【駆動先アトリビュート】", align="left")
        cmds.button(label="リスト更新", command=self.update_driven_attr_list)
        cmds.setParent("..")
        self.driven_attr_list = cmds.textScrollList(numberOfRows=3, allowMultiSelection=False, height=55)

        cmds.separator(height=5, style="in")
        cmds.text(label="■ 計算式（例: driver * 2 など）:", align="left")
        cmds.text(label="　 driver は「スライダーの値（0〜1）」のこと。スライダーで動かす時は消さないでね（frame だけの式なら消してもOK）", align="left")
        self.expr_formula_field = cmds.textField(text="driver")
        cmds.text(label="よく使う計算式（押すと上に入ります）:", align="left")
        cmds.rowLayout(numberOfColumns=4, columnWidth4=(70, 70, 90, 100))
        cmds.button(label="そのまま", command=lambda *a: self.set_formula_cmd("driver"))
        cmds.button(label="× 2", command=lambda *a: self.set_formula_cmd("driver * 2"))
        cmds.button(label="逆向き", command=lambda *a: self.set_formula_cmd("driver * -1"))
        cmds.button(label="反転（1-driver）", command=lambda *a: self.set_formula_cmd("1 - driver"))
        cmds.setParent("..")
        cmds.text(label="関数を使った例（押すと上に入ります）:", align="left")
        cmds.rowLayout(numberOfColumns=4, columnWidth4=(70, 84, 56, 120))
        cmds.button(label="sin(frame)", command=lambda *a: self.set_formula_cmd("sin(frame * 0.3)"))
        cmds.button(label="noise(frame)", command=lambda *a: self.set_formula_cmd("noise(frame * 0.3)"))
        cmds.button(label="rand(1)", command=lambda *a: self.set_formula_cmd("rand(1)"))
        cmds.button(label="rand(最小, 最大)", command=lambda *a: self.set_formula_cmd("rand(0, 10)"))
        cmds.setParent("..")

        cmds.separator(height=5, style="none")
        cmds.button(label="エクスプレッション連携実行", height=32, bgc=[0.3, 0.4, 0.6], command=self.link_attributes_with_formula)

        cmds.setParent(main_layout)

        # ====================================================
        # 3. アトリビュート追加・削除 (v2で追加)
        # ====================================================
        cmds.frameLayout(
            label="3. アトリビュート追加・削除",
            collapsable=True,
            collapse=True,
            marginWidth=8,
            marginHeight=8,
            bgc=[0.25, 0.25, 0.25],
            borderVisible=True
        )
        cmds.columnLayout(adjustableColumn=True, rowSpacing=6)
        cmds.text(label="3. アトリビュート追加・削除", align="left", font="boldLabelFont", height=26, enableBackground=True, bgc=[0.55, 0.35, 0.08])

        cmds.text(label="追加するアトリビュート名（改行・カンマ区切り）:", align="left")
        self.add_names_field = cmds.scrollField(text="", wordWrap=True, height=60)

        self.add_type_omg = cmds.optionMenuGrp(label="タイプ", columnWidth2=(70, 220))
        for t in ["float", "integer", "bool", "string", "vector"]:
            cmds.menuItem(label=t)

        cmds.button(label="選択オブジェクトに追加", height=32, bgc=[0.3, 0.5, 0.3], command=self.add_attrs_cmd)

        cmds.separator(height=6, style="in")

        cmds.text(label="削除するアトリビュート（リストから選んでください）:", align="left")
        cmds.button(label="選択中のオブジェクトの消せるアトリビュートを出す", height=28, bgc=[0.35, 0.35, 0.35], command=self.refresh_del_attr_list_cmd)
        self.del_attr_list = cmds.textScrollList(numberOfRows=5, allowMultiSelection=True, height=90)
        cmds.button(label="選んだアトリビュートを削除", height=32, bgc=[0.6, 0.3, 0.3], command=self.delete_attrs_cmd)

        cmds.setParent(main_layout)

        cmds.showWindow(self.win_id)

    # --- コントローラー生成のロジック ---
    def create_controller_cmd(self, *args):
        ctrl_type = cmds.optionMenuGrp(self.type_omg, query=True, value=True)
        ctrl_name = cmds.textFieldGrp(self.name_field, query=True, text=True)
        color_idx = self.color_map.get(cmds.optionMenuGrp(self.color_omg, query=True, value=True), 17)
        box_color_idx = self.color_map.get(cmds.optionMenuGrp(self.box_color_omg, query=True, value=True), 2)
        text_color_idx = self.color_map.get(cmds.optionMenuGrp(self.text_color_omg, query=True, value=True), 16)

        if not ctrl_name:
            cmds.warning("名前を入力してください。")
            return

        # 同じ名前が既にある場合は _2, _3 と番号を付ける（2個目で部品が作られない問題の対策）
        if cmds.objExists(ctrl_name):
            base_name = ctrl_name
            num = 2
            while cmds.objExists(base_name + "_" + str(num)):
                num += 1
            ctrl_name = base_name + "_" + str(num)

        if ctrl_type != "Border - Square Box":
            if ctrl_type == "XY - Square Box":
                box_shape = cmds.curve(d=1, p=[(0,0,0), (1,0,0), (1,1,0), (0,1,0), (0,0,0)], k=[0,1,2,3,4], name=(ctrl_name + "_boxTemplate"))
            elif ctrl_type == "X - Square Box":
                box_shape = cmds.curve(d=1, p=[(0,-0.076,0), (1,-0.076,0), (1,0.076,0), (0,-0.076,0), (0,-0.076,0)], k=[0,1,2,3,4], name=(ctrl_name + "_boxTemplate"))
            elif ctrl_type == "Y - Square Box":
                box_shape = cmds.curve(d=1, p=[(-0.076,0,0), (0.076,0,0), (0.076,1,0), (-0.076,1,0), (-0.076,0,0)], k=[0,1,2,3,4], name=(ctrl_name + "_boxTemplate"))

            shapes = cmds.listRelatives(box_shape, shapes=True)
            if shapes:
                box_sh = cmds.rename(shapes[0], (box_shape + "Shape"))
                cmds.setAttr((box_sh + ".overrideEnabled"), 1)
                cmds.setAttr((box_sh + ".overrideDisplayType"), 0)
                cmds.setAttr((box_sh + ".overrideColor"), box_color_idx)

            grp = cmds.group(empty=True, name=(ctrl_name + "_grp"))
            cmds.parent(box_shape, grp)

            # 四角い枠はうっかり動かさないようロック（全体の移動はグループで）
            for attr in ["tx", "ty", "tz", "rx", "ry", "rz", "sx", "sy", "sz"]:
                cmds.setAttr((box_shape + "." + attr), lock=True)

            ctrl = cmds.circle(c=(0,0,0), nr=(0,0,1), sw=360, r=0.15, d=3, s=8, ch=True, name=ctrl_name)[0]
            ctrl_sh = cmds.listRelatives(ctrl, shapes=True)
            if ctrl_sh:
                cmds.setAttr((ctrl_sh[0] + ".overrideEnabled"), 1)
                cmds.setAttr((ctrl_sh[0] + ".overrideColor"), color_idx)

            cmds.parent(ctrl, grp)

            _make_label(grp, ctrl_name, text_color_idx)
            _watch_name(ctrl)

            if ctrl_type == "XY - Square Box":
                cmds.transformLimits(ctrl, tx=(0, 1), etx=(True, True), ty=(0, 1), ety=(True, True))
                lock_attrs = ["tz", "rx", "ry", "rz", "sx", "sy", "sz", "v"]
            elif ctrl_type == "X - Square Box":
                cmds.transformLimits(ctrl, tx=(0, 1), etx=(True, True), ty=(0, 0), ety=(True, True))
                cmds.setAttr((ctrl + ".ty"), 0)
                lock_attrs = ["ty", "tz", "rx", "ry", "rz", "sx", "sy", "sz", "v"]
            elif ctrl_type == "Y - Square Box":
                cmds.transformLimits(ctrl, tx=(0, 0), etx=(True, True), ty=(0, 1), ety=(True, True))
                cmds.setAttr((ctrl + ".tx"), 0)
                lock_attrs = ["tx", "tz", "rx", "ry", "rz", "sx", "sy", "sz", "v"]

            for attr in lock_attrs:
                cmds.setAttr((ctrl + "." + attr), lock=True, keyable=False, channelBox=False)

            cmds.select(ctrl)
        else:
            box_shape = cmds.curve(d=1, p=[(0,0,0), (1,0,0), (1,1,0), (0,1,0), (0,0,0)], k=[0,1,2,3,4], name=(ctrl_name + "_border"))
            shapes = cmds.listRelatives(box_shape, shapes=True)
            if shapes:
                box_sh = cmds.rename(shapes[0], (box_shape + "Shape"))
                cmds.setAttr((box_sh + ".overrideEnabled"), 1)
                cmds.setAttr((box_sh + ".overrideDisplayType"), 0)
                cmds.setAttr((box_sh + ".overrideColor"), box_color_idx)

        print("Done: " + ctrl_name)

    # --- アトリビュート追加・削除のロジック (v2で追加) ---
    def add_attrs_cmd(self, *args):
        raw_text = cmds.scrollField(self.add_names_field, query=True, text=True)
        names = [p.strip() for line in raw_text.splitlines() for p in line.split(',') if p.strip()]
        if not names:
            cmds.warning("アトリビュート名が入力されていません。")
            return

        attr_type = cmds.optionMenuGrp(self.add_type_omg, query=True, value=True)
        selection = cmds.ls(sl=True)

        if not selection:
            cmds.warning("オブジェクトが選択されていません。")
            return

        for obj in selection:
            for name in names:
                try:
                    if attr_type == "float":
                        cmds.addAttr(obj, longName=name, attributeType="float", keyable=True)
                    elif attr_type == "integer":
                        cmds.addAttr(obj, longName=name, attributeType="long", keyable=True)
                    elif attr_type == "bool":
                        cmds.addAttr(obj, longName=name, attributeType="bool", keyable=True)
                    elif attr_type == "string":
                        cmds.addAttr(obj, longName=name, dataType="string")
                    elif attr_type == "vector":
                        cmds.addAttr(obj, longName=name, attributeType="float3", keyable=True)
                        cmds.addAttr(obj, longName=name + "X", attributeType="float", parent=name, keyable=True)
                        cmds.addAttr(obj, longName=name + "Y", attributeType="float", parent=name, keyable=True)
                        cmds.addAttr(obj, longName=name + "Z", attributeType="float", parent=name, keyable=True)
                    print(f"追加成功: '{obj}' -> '{name}'")
                except Exception as e:
                    print(f"追加エラー: '{obj}' -> '{name}': {e}")

        cmds.confirmDialog(title="完了", message=f"{len(selection)}個のオブジェクトに {len(names)}個のアトリビュートを追加しました。", button=["OK"])

    def refresh_del_attr_list_cmd(self, *args):
        cmds.textScrollList(self.del_attr_list, edit=True, removeAll=True)
        selection = cmds.ls(sl=True)
        if not selection:
            cmds.warning("オブジェクトが選択されていません。")
            return
        obj = selection[0]
        attrs = cmds.listAttr(obj, userDefined=True) or []
        for a in attrs:
            cmds.textScrollList(self.del_attr_list, edit=True, append=a)

    def delete_attrs_cmd(self, *args):
        names = cmds.textScrollList(self.del_attr_list, query=True, selectItem=True) or []
        if not names:
            cmds.warning("削除するアトリビュートが選ばれていません。先に上のボタンでアトリビュートを出して、リストから選んでください。")
            return

        selection = cmds.ls(sl=True)
        if not selection:
            cmds.warning("オブジェクトが選択されていません。")
            return

        success_count = 0
        for obj in selection:
            for name in names:
                try:
                    if cmds.attributeQuery(name, node=obj, exists=True):
                        cmds.deleteAttr(f"{obj}.{name}")
                        print(f"削除成功: '{obj}' -> '{name}'")
                        success_count += 1
                    else:
                        print(f"スキップ (存在しません): '{obj}' -> '{name}'")
                except Exception as e:
                    print(f"削除エラー: '{obj}' -> '{name}': {e}")

        cmds.confirmDialog(title="完了", message=f"処理が完了しました（削除成功件数: {success_count}件）。", button=["OK"])
        self.refresh_del_attr_list_cmd()

    # --- エクスプレッション連携のロジック ---
    def update_driver_attr_list(self, *args):
        target = cmds.textField(self.driver_field, query=True, text=True).strip()
        if not target or not cmds.objExists(target):
            cmds.warning("有効な駆動元オブジェクトが指定されていません。")
            return

        all_attrs = cmds.listAttr(target, keyable=True, unlocked=True) or []

        # ヒストリから blendShape ノードを探し、設定されたターゲット名（エイリアス）を取得する
        history = cmds.listHistory(target, pruneDagObjects=True) or []
        for hist in history:
            if cmds.nodeType(hist) == "blendShape":
                # エイリアス（ウェイトの名前）の一覧を取得
                aliases = cmds.aliasAttr(hist, q=True) or []
                # aliasAttr は [aliasName, plugName, aliasName, plugName, ...] の形式で返すため偶数番目を取り出す
                bs_attrs = [aliases[i] for i in range(0, len(aliases), 2)]
                all_attrs.extend(bs_attrs)

        cmds.textScrollList(self.driver_attr_list, edit=True, removeAll=True)
        if all_attrs:
            cmds.textScrollList(self.driver_attr_list, edit=True, append=sorted(list(set(all_attrs))))

    def set_driver(self, *args):
        sel = cmds.ls(sl=True)
        if sel:
            cmds.textField(self.driver_field, edit=True, text=sel[0])
            self.update_driver_attr_list()
        else:
            cmds.warning("オブジェクトを選択してください。")

    def update_driven_attr_list(self, *args):
        target_text = cmds.textField(self.driven_field, query=True, text=True).strip()
        if not target_text:
            cmds.warning("有効な駆動先オブジェクトが指定されていません。")
            return
        target_list = [p.strip() for p in target_text.replace(",", " ").split() if p.strip()]
        target = target_list[0]

        if not cmds.objExists(target):
            cmds.warning(f"オブジェクト '{target}' が存在しません。")
            return

        all_attrs = cmds.listAttr(target, keyable=True, unlocked=True) or []

        # ヒストリから blendShape ノードを探し、設定されたターゲット名（エイリアス）を取得する
        history = cmds.listHistory(target, pruneDagObjects=True) or []
        for hist in history:
            if cmds.nodeType(hist) == "blendShape":
                aliases = cmds.aliasAttr(hist, q=True) or []
                bs_attrs = [aliases[i] for i in range(0, len(aliases), 2)]
                all_attrs.extend(bs_attrs)

        cmds.textScrollList(self.driven_attr_list, edit=True, removeAll=True)
        if all_attrs:
            cmds.textScrollList(self.driven_attr_list, edit=True, append=sorted(list(set(all_attrs))))

    def set_driven(self, *args):
        sel = cmds.ls(sl=True)
        if sel:
            cmds.textField(self.driven_field, edit=True, text=", ".join(sel))
            self.update_driven_attr_list()
        else:
            cmds.warning("オブジェクトを選択してください。")

    def set_formula_cmd(self, formula_text):
        cmds.textField(self.expr_formula_field, edit=True, text=formula_text)

    def link_attributes_with_formula(self, *args):
        driver = cmds.textField(self.driver_field, query=True, text=True).strip()
        driven_text = cmds.textField(self.driven_field, query=True, text=True).strip()
        formula = cmds.textField(self.expr_formula_field, query=True, text=True).strip()

        if not driver or not driven_text:
            cmds.warning("駆動元および駆動先オブジェクトを指定してください。")
            return

        if "driver" not in formula:
            answer = cmds.confirmDialog(
                title="確認",
                message="計算式に driver が入っていません。\ndriver は「スライダーの値（0〜1）」のことです。\nこのまま実行しますか？",
                button=["やめる", "このまま実行"],
                defaultButton="やめる",
                cancelButton="やめる",
                dismissString="やめる"
            )
            if answer != "このまま実行":
                return

        sel_driver_attr = cmds.textScrollList(self.driver_attr_list, query=True, selectItem=True)
        sel_driven_attr = cmds.textScrollList(self.driven_attr_list, query=True, selectItem=True)

        if not sel_driver_attr or not sel_driven_attr:
            cmds.warning("駆動元・駆動先のアトリビュートをリストから選択してください。")
            return

        driver_attr = sel_driver_attr[0]
        driven_attr = sel_driven_attr[0]
        driven_list = [p.strip() for p in driven_text.replace(",", " ").split() if p.strip()]

        expr_lines = []
        for driven in driven_list:
            target_obj = driven
            if cmds.attributeQuery(driven_attr, node=driven, exists=True):
                target_obj = driven
            else:
                history = cmds.listHistory(driven, pruneDagObjects=True) or []
                found_node = None
                for hist in history:
                    # アトリビュート名、またはブレンドシェイプのエイリアスとして存在するかチェック
                    if cmds.attributeQuery(driven_attr, node=hist, exists=True):
                        found_node = hist
                        break
                    else:
                        aliases = cmds.aliasAttr(hist, q=True) or []
                        if driven_attr in aliases:
                            found_node = hist
                            break
                if found_node:
                    target_obj = found_node
                else:
                    cmds.warning(f"オブジェクト '{driven}' およびそのヒストリに属性 '{driven_attr}' が見つかりませんでした。")
                    continue

            driver_full = f"{driver}.{driver_attr}"
            formatted_formula = formula.replace("driver", driver_full)
            expr_lines.append(f"{target_obj}.{driven_attr} = {formatted_formula};")

        if expr_lines:
            expr_string = "\n".join(expr_lines)
            expr_name = f"{driver}_{driver_attr}_to_{driven_attr}_expr"
            if cmds.objExists(expr_name):
                cmds.delete(expr_name)
            cmds.expression(name=expr_name, string=expr_string)
            cmds.confirmDialog(title="完了", message=f"エクスプレッション連携を設定しました！\n\n{expr_string}", button=["OK"])

MgSlimAccordionToolSuite().show()
