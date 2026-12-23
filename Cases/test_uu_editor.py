# coding=utf-8
"""UU 工具编辑器（TinyMCE）UI 自动化用例：覆盖需求文档 R001 ~ R011。

目录分层：
    Cases（本文件） -> PageObjects（EditorPage / DialogPage）
                   -> Locators（UuLocator）
                   -> Common（BasePage / 配置 / 日志 / 截图 / 驱动）
    TestDatas（uu_datas.py）提供输入数据与预期值。
"""
import time

import pytest

from TestDatas import uu_datas as D


class TestUutool:

    # ==========================================================================
    # 需求1（R001）：段落格式 —— 一级标题 + 二级标题 + 预览
    # ==========================================================================
    @pytest.mark.parametrize("case", D.R001_CASES, ids=[c["case_id"] for c in D.R001_CASES])
    def test_Uutool_R001(self, driver, editor, case):
        line1, line2 = case["line1"], case["line2"]
        editor.clean()
        editor.type_lines([line1, line2])
        # 第一行 -> 一级标题
        editor.select_line(0)
        editor.selectbox("样式", "一级标题")
        # 第二行 -> 二级标题
        editor.select_line(1)
        editor.selectbox("样式", "二级标题")
        # 查看 -> 预览
        editor.click_menu("查看", "预览")
        time.sleep(1.5)
        # 显式断言：两行分别被设置成一级标题、二级标题，且文字内容与输入一致
        content = editor.content()
        assert "<h1>" in content and line1 in content, "第1行未设置成一级标题：%s" % content
        assert "<h2>" in content and line2 in content, "第2行未设置成二级标题：%s" % content
        editor.deselect()

    # ==========================================================================
    # 需求2（R002）：粗体 + 斜体 + 下划线 + 删除线 叠加
    # ==========================================================================
    @pytest.mark.parametrize("case", D.R002_CASES, ids=[c["case_id"] for c in D.R002_CASES])
    def test_Uutool_R002(self, driver, editor, case):
        text = case["text"]
        editor.clean()
        editor.type_lines([text])
        editor.select_all()
        editor.toolbar("粗体")
        editor.select_all()
        editor.toolbar("斜体")
        editor.select_all()
        editor.toolbar("下划线")
        editor.select_all()
        editor.toolbar("删除线")
        time.sleep(0.5)
        # 显式断言：加粗、倾斜、下划线、删除线四种效果都应用到了正文上
        content = editor.content()
        assert text in content, "正文内容不正确：%s" % content
        assert "<strong>" in content, "加粗未生效：%s" % content
        assert "<em>" in content, "倾斜未生效：%s" % content
        assert "underline" in content, "下划线未生效：%s" % content
        assert "line-through" in content, "删除线未生效：%s" % content
        editor.deselect()

    # ==========================================================================
    # 需求3（R003）：有序列表 + 无序列表
    # ==========================================================================
    @pytest.mark.parametrize("case", D.R003_CASES, ids=[c["case_id"] for c in D.R003_CASES])
    def test_Uutool_R003(self, driver, editor, case):
        line1, line2 = case["line1"], case["line2"]
        editor.clean()
        editor.type_lines([line1, line2])
        editor.select_line(0)
        editor.toolbar("有序列表")
        editor.select_line(1)
        editor.toolbar("无序列表")
        time.sleep(0.5)
        # 显式断言：第1行在有序列表 ol 里，第2行在无序列表 ul 里
        content = editor.content()
        assert "<ol>" in content and line1 in content, "第1行未转有序列表：%s" % content
        assert "<ul>" in content and line2 in content, "第2行未转无序列表：%s" % content
        editor.deselect()

    # ==========================================================================
    # 需求4（R004）：字体 Arial Black + 字号 18pt
    # ==========================================================================
    @pytest.mark.parametrize("case", D.R004_CASES, ids=[c["case_id"] for c in D.R004_CASES])
    def test_Uutool_R004(self, driver, editor, case):
        text = case["text"]
        editor.clean()
        editor.type_lines([text])
        editor.select_all()
        editor.selectbox("字体", "Arial Black")
        editor.select_all()
        editor.selectbox("字体大小", "18pt")
        time.sleep(0.5)
        # 显式断言：字体为 Arial Black、字号为 18pt
        content = editor.content().lower()
        assert text in content, "正文内容不正确：%s" % content
        assert "arial black" in content, "字体未设置成 Arial Black：%s" % content
        assert "18pt" in content, "字号未设置成 18pt：%s" % content
        editor.deselect()

    # ==========================================================================
    # 需求5（R005）：插入链接
    # ==========================================================================
    def test_Uutool_R005(self, driver, editor, dialog):
        data = D.R005_DATA
        editor.clean()
        editor.type_lines([data["text"]])
        editor.select_all()
        editor.click_menu("插入", "链接...")
        # 需求文档写的是"URL输入框"，实际对话框中该输入框的标签文字是【地址】
        dialog.input("地址", data["url"])
        dialog.button("保存")
        time.sleep(1.0)
        # 显式断言：正文已被包成超链接，且链接地址正确
        content = editor.content()
        assert 'href="%s"' % data["url"] in content, "链接地址不正确：%s" % content
        assert ">%s<" % data["text"] in content, "链接文字不正确：%s" % content
        editor.deselect()

    # ==========================================================================
    # 需求6（R006）：插入 3 行 4 列表格 + 合并第一行单元格 + 居中对齐
    # ==========================================================================
    def test_Uutool_R006(self, driver, editor):
        data = D.R006_DATA
        rows, cols = data["rows"], data["cols"]
        editor.clean()
        editor.to_editor().click()
        editor.insert_table(rows, cols)
        editor.to_editor()
        editor.select_cells(editor.table_cells(), cols, rows)
        editor.toolbar("居中对齐")
        # 选中表格第一行 -> 右键 -> 单元格 -> 合并单元格
        editor.to_editor()
        first_row_cells = editor.table_row_cells(1)
        editor.select_cells(first_row_cells, cols, 1)
        editor.context_menu(first_row_cells[0], "单元格", "合并单元格")
        # 依次输入三行内容
        editor.fill_table_row(1, data["row1"])
        editor.fill_table_row(2, data["row2"])
        editor.fill_table_row(3, data["row3"])
        time.sleep(0.8)
        # 显式断言：表格 3 行、第一行合并成一个单元格、内容居中且文字正确
        content = editor.content()
        compact = content.replace(" ", "")
        assert content.count("<tr") == rows, "表格行数不是 %d 行：%s" % (rows, content)
        assert 'colspan="%d"' % cols in compact, "第一行未合并成一个单元格：%s" % content
        assert "text-align:center" in compact, "单元格内容未居中：%s" % content
        for cell_text in data["expected_cells"]:
            assert cell_text in content, "单元格内容缺失「%s」：%s" % (cell_text, content)
        editor.deselect()

    # ==========================================================================
    # 需求7（R007）：插入图片（一般页 + 高级页）
    # ==========================================================================
    def test_Uutool_R007(self, driver, editor, dialog):
        data = D.R007_DATA
        editor.clean()
        editor.to_editor().click()
        editor.click_menu("插入", "图片...")
        dialog.input("源", data["src"])
        time.sleep(2.5)
        dialog.input("替代描述", data["alt"])
        # 保持比例：锁形按钮默认锁定（aria-pressed=true），按需求要求点击一次解除锁定
        dialog.keep_ratio()
        dialog.input("宽度", data["width"])
        dialog.input("高度", data["height"])
        # 高级标签页
        dialog.tab("高级")
        dialog.input("垂直间距", data["vspace"])
        dialog.input("水平间距", data["hspace"])
        dialog.input("边框宽度", data["border_width"])
        dialog.select("边框样式", data["border_style"])
        dialog.button("保存")
        time.sleep(1.5)
        # 把编辑器滚动到视口顶部，保证截图能完整拍到图片及其边框、间距效果
        editor.scroll_into_view()
        # 显式断言：图片 200×200、边框 2px 实线、外边距（垂直 / 水平间距）10px
        content = editor.content()
        compact = content.replace(" ", "")
        assert ('width="%s"' % data["width"]) in compact \
            and ('height="%s"' % data["height"]) in compact, \
            "图片尺寸不是 %s×%s：%s" % (data["width"], data["height"], content)
        assert ('alt="%s"' % data["alt"]) in compact, "替代描述不正确：%s" % content
        assert ("border-width:%spx" % data["border_width"]) in compact, \
            "边框宽度不是 %spx：%s" % (data["border_width"], content)
        assert "border-style:solid" in compact, "边框样式不是实线：%s" % content
        assert ("margin:%spx" % data["vspace"]) in compact, \
            "垂直 / 水平间距不是 %spx：%s" % (data["vspace"], content)
        editor.deselect()

    # ==========================================================================
    # 需求8（R008）：代码格式 + 源代码视图
    # ==========================================================================
    def test_Uutool_R008(self, driver, editor, dialog):
        data = D.R008_DATA
        editor.clean()
        editor.type_lines([data["text"]])
        editor.select_all()
        editor.click_menu("格式", "代码")
        editor.click_menu("查看", "源代码")
        time.sleep(1.5)
        # 显式断言：源代码窗口里正文被 <code> 标签包住
        source = dialog.source_text()
        assert "<code>" in source, "未生成代码格式：%s" % source
        assert data["text"] in source, "源代码内容不正确：%s" % source
        editor.deselect()

    # ==========================================================================
    # 需求9（R009）：复制HTML + 下载HTML
    # ==========================================================================
    def test_Uutool_R009(self, driver, editor):
        data = D.R009_DATA
        editor.clean()
        editor.type_lines([data["text"]])
        editor.copy_html()
        editor.download_html()
        # 显式断言：复制 / 下载的都是当前正文内容（按钮点击未报错且正文存在）
        content = editor.content()
        assert data["text"] in content, "正文内容不正确：%s" % content
        editor.deselect()

    # ==========================================================================
    # 需求10（R010）：查找并替换
    # ==========================================================================
    def test_Uutool_R010(self, driver, editor, dialog):
        data = D.R010_DATA
        editor.clean()
        editor.type_lines([data["text"]])
        editor.click_menu("编辑", "查找并替换...")
        dialog.input_by_placeholder("寻找", data["find"])
        dialog.input_by_placeholder("替换为", data["replace"])
        dialog.button("寻找")
        dialog.button("替换全部")
        time.sleep(1.0)
        # 显式断言：所有"测试"都被替换成"比赛"
        content = editor.content()
        assert data["expected"] in content, "替换结果不正确：%s" % content
        assert data["find"] not in content, "正文中仍存在未被替换的「%s」：%s" % (data["find"], content)
        editor.deselect()

    # ==========================================================================
    # 需求11（R011）：文本颜色 —— 红色
    # ==========================================================================
    def test_Uutool_R011(self, driver, editor):
        data = D.R011_DATA
        editor.clean()
        editor.type_lines([data["text"]])
        editor.select_all()
        editor.hover_menu("格式", "文本颜色")
        editor.click_color(data["color_name"])
        # 显式断言：正文文字颜色已变成红色 #e03e2d
        content = editor.content().lower()
        assert data["color_value"] in content, "文字颜色未设置成红色：%s" % content
        assert data["text"] in content, "正文内容不正确：%s" % content
        editor.deselect()
