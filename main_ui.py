import flet as ft
import os
import threading
import send2trash
from cleaner_core import Scanner, AIAnalyzer, SafetyGuard

def main(page: ft.Page):
    page.title = "AI Smart Cleaner"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.window_width = 1000
    page.window_height = 800
    page.padding = 20

    # 初始化核心组件
    # 注意：AIAnalyzer 初始化可能较慢，建议异步或在需要时加载
    analyzer = None 

    # 状态变量
    scan_results = [] # 存储扫描结果字典
    min_size_mb = 50  # 默认扫描50MB以上的文件
    
    # UI 组件
    status_text = ft.Text("就绪", size=16)
    progress_bar = ft.ProgressBar(visible=False)
    
    # 文件大小滑块
    size_slider_label = ft.Text(f"扫描文件大小: ≥ {min_size_mb} MB", size=14, weight=ft.FontWeight.BOLD)
    
    def on_slider_change(e):
        nonlocal min_size_mb
        min_size_mb = int(e.control.value)
        size_slider_label.value = f"扫描文件大小: ≥ {min_size_mb} MB"
        page.update()
    
    size_slider = ft.Slider(
        min=0,
        max=100,
        divisions=100,
        value=min_size_mb,
        label="{value} MB",
        on_change=on_slider_change
    )
    
    # 结果表格
    results_table = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("选择")),
            ft.DataColumn(ft.Text("文件名")),
            ft.DataColumn(ft.Text("大小 (MB)"), numeric=True),
            ft.DataColumn(ft.Text("风险等级"), numeric=True),
            ft.DataColumn(ft.Text("AI 建议")),
            ft.DataColumn(ft.Text("操作")),
        ],
        rows=[],
        expand=True,
        visible=False
    )

    def add_log(message: str):
        status_text.value = message
        page.update()

    def load_model():
        nonlocal analyzer
        if analyzer is None:
            add_log("正在加载 AI 模型 (Qwen2.5)... 这可能需要几秒钟")
            progress_bar.visible = True
            page.update()
            try:
                analyzer = AIAnalyzer()
                if not analyzer.llm:
                    add_log("警告: 未找到模型文件，AI 功能将不可用。请查看 build_instruction.md")
                else:
                    add_log("AI 模型加载成功")
            except Exception as e:
                add_log(f"模型加载出错: {str(e)}")
            finally:
                progress_bar.visible = False
                page.update()

    def start_scan(e):
        # 在新线程中运行扫描，避免卡死 UI
        threading.Thread(target=run_scan_process, daemon=True).start()

    def run_scan_process():
        # 1. 加载模型 (如果还没加载)
        load_model()
        
        # 2. 使用当前滑块的值创建新的 Scanner 实例
        current_scanner = Scanner(min_size_mb=min_size_mb)
        
        # 3. 扫描文件
        add_log(f"正在扫描大文件 (≥{min_size_mb}MB)...")
        progress_bar.visible = True
        page.update()
        
        try:
            files = current_scanner.scan()
            scan_results.clear()
            
            if not files:
                add_log(f"未发现大于 {min_size_mb}MB 的文件")
                progress_bar.visible = False
                page.update()
                return

            add_log(f"扫描完成，发现 {len(files)} 个文件。正在进行 AI 分析...")
            
            # 3. AI 分析
            results_table.rows.clear()
            results_table.visible = True
            
            for i, file_info in enumerate(files):
                add_log(f"正在分析 ({i+1}/{len(files)}): {file_info['name']}")
                
                if analyzer and analyzer.llm:
                    analysis = analyzer.analyze_file(file_info)
                else:
                    analysis = {
                        "safe": False, 
                        "risk_level": -1, 
                        "description": "模型未加载", 
                        "reason": "N/A"
                    }
                
                # 合并结果
                file_info.update(analysis)
                scan_results.append(file_info)
                
                # 添加到表格行
                try:
                    risk_level = int(file_info.get('risk_level', 10))
                except (ValueError, TypeError):
                    risk_level = 10
                
                # 风险等级颜色
                risk_color = ft.Colors.GREEN if risk_level < 3 else \
                             ft.Colors.ORANGE if risk_level < 7 else ft.Colors.RED
                
                # 默认勾选安全的文件
                is_safe = file_info.get('safe', False)
                
                # 打开文件夹的回调
                def open_folder(e, path=file_info['path']):
                    try:
                        folder = os.path.dirname(path)
                        os.startfile(folder)
                    except Exception as ex:
                        print(f"打开文件夹失败: {ex}")

                row = ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Checkbox(value=is_safe, data=file_info)),
                        ft.DataCell(ft.Column([
                            ft.Text(file_info['name'], weight=ft.FontWeight.BOLD),
                            ft.Text(file_info['path'], size=10, color=ft.Colors.GREY, overflow=ft.TextOverflow.ELLIPSIS)
                        ], spacing=2, alignment=ft.MainAxisAlignment.CENTER)),
                        ft.DataCell(ft.Text(str(file_info['size_mb']))),
                        ft.DataCell(ft.Text(str(file_info.get('risk_level', '?')), color=risk_color, weight=ft.FontWeight.BOLD)),
                        ft.DataCell(ft.Text(file_info.get('reason', 'N/A'), size=12, overflow=ft.TextOverflow.ELLIPSIS)),
                        ft.DataCell(ft.IconButton(
                            icon=ft.Icons.FOLDER_OPEN, 
                            tooltip="打开所在文件夹",
                            on_click=open_folder
                        )),
                    ]
                )
                results_table.rows.append(row)
                page.update()

            add_log(f"分析完成。共 {len(files)} 个文件。请勾选要清理的文件。")

        except Exception as e:
            add_log(f"发生错误: {str(e)}")
        finally:
            progress_bar.visible = False
            page.update()

    def clean_files(e):
        # 获取所有勾选的行
        files_to_delete = []
        for row in results_table.rows:
            checkbox = row.cells[0].content
            if checkbox.value:
                files_to_delete.append(checkbox.data)
        
        if not files_to_delete:
            page.open(ft.SnackBar(ft.Text("未选择任何文件")))
            return

        # 确认对话框
        def close_dlg(e):
            dlg_modal.open = False
            page.update()

        def confirm_delete(e):
            close_dlg(e)
            perform_delete(files_to_delete)

        dlg_modal = ft.AlertDialog(
            modal=True,
            title=ft.Text("确认清理"),
            content=ft.Text(f"确定要将 {len(files_to_delete)} 个文件移动到回收站吗？"),
            actions=[
                ft.TextButton("取消", on_click=close_dlg),
                ft.TextButton("确定", on_click=confirm_delete),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )

        page.dialog = dlg_modal
        dlg_modal.open = True
        page.update()

    def perform_delete(files):
        count = 0
        errors = 0
        for f in files:
            try:
                send2trash.send2trash(f['path'])
                count += 1
            except Exception as e:
                errors += 1
                print(f"删除失败 {f['path']}: {e}")
        
        message = f"清理完成: 成功 {count} 个"
        if errors > 0:
            message += f", 失败 {errors} 个"
        
        page.open(ft.SnackBar(ft.Text(message)))
        results_table.rows.clear()
        results_table.visible = False
        add_log(message + "。请重新扫描。")
        page.update()

    def on_export_click(e):
        if not scan_results:
            page.open(ft.SnackBar(ft.Text("请先扫描文件！")))
            return

        # 创建临时 scanner 实例用于导出
        temp_scanner = Scanner()
        success, path = temp_scanner.export_scan_results(scan_results)
        
        if success:
            page.open(ft.SnackBar(ft.Text(f"✅ 报告已导出至: {path}")))
            try:
                # 自动打开文件夹位置
                os.startfile(os.path.dirname(os.path.abspath(path)))
            except:
                pass
        else:
            page.open(ft.SnackBar(ft.Text(f"❌ 导出失败: {path}")))

    # 布局构建
    header = ft.Row(
        [
            ft.Icon(ft.Icons.CLEANING_SERVICES, size=40, color=ft.Colors.BLUE),
            ft.Column([
                ft.Text("AI Smart Cleaner", size=24, weight=ft.FontWeight.BOLD),
                ft.Text("基于 Qwen2.5 本地大模型的智能 C 盘清理工具", size=12, color=ft.Colors.GREY),
            ])
        ],
        alignment=ft.MainAxisAlignment.CENTER
    )

    action_bar = ft.Column(
        [
            ft.Row(
                [
                    size_slider_label,
                    ft.Container(content=size_slider, expand=True),
                ],
                alignment=ft.MainAxisAlignment.CENTER
            ),
            ft.Row(
                [
                    ft.ElevatedButton(
                        "开始智能扫描", 
                        icon=ft.Icons.SEARCH, 
                        on_click=start_scan,
                        style=ft.ButtonStyle(bgcolor=ft.Colors.BLUE, color=ft.Colors.WHITE)
                    ),
                    ft.ElevatedButton(
                        "一键清理选中", 
                        icon=ft.Icons.DELETE_SWEEP, 
                        on_click=clean_files,
                        style=ft.ButtonStyle(bgcolor=ft.Colors.RED, color=ft.Colors.WHITE)
                    ),
                    ft.ElevatedButton(
                        "导出审计报告 (.csv)",
                        icon=ft.Icons.FILE_DOWNLOAD,
                        on_click=on_export_click,
                        style=ft.ButtonStyle(bgcolor=ft.Colors.BLUE_GREY_100, color=ft.Colors.BLACK)
                    ),
                ],
                alignment=ft.MainAxisAlignment.CENTER
            )
        ],
        spacing=10
    )

    log_area = ft.Container(
        content=ft.Column([
            status_text,
            progress_bar
        ]),
        padding=10,
        bgcolor=ft.Colors.BLUE_50,
        border_radius=10
    )

    scrollable_table = ft.Column(
        [results_table],
        scroll=ft.ScrollMode.AUTO,
        expand=True
    )

    page.add(
        header,
        ft.Divider(),
        action_bar,
        ft.Divider(height=10, color=ft.Colors.TRANSPARENT),
        log_area,
        ft.Divider(height=10, color=ft.Colors.TRANSPARENT),
        scrollable_table
    )

if __name__ == "__main__":
    ft.app(target=main)
