import os
import sys
import site
import json
import re
import ast
import time
import csv
import datetime
import logging
from typing import List, Dict, Optional

# 尝试自动添加 NVIDIA 库路径
def add_nvidia_paths():
    # 1. 处理 PyInstaller 打包后的环境
    if getattr(sys, 'frozen', False):
        base_path = sys._MEIPASS
        # 假设我们将 DLL 打包到了 'nvidia_dlls' 目录
        dll_path = os.path.join(base_path, 'nvidia_dlls')
        if os.path.exists(dll_path):
            try:
                os.add_dll_directory(dll_path)
                os.environ['PATH'] = dll_path + os.pathsep + os.environ['PATH']
            except Exception:
                pass
        return

    # 2. 处理开发环境
    try:
        site_packages = site.getsitepackages()
        for sp in site_packages:
            nvidia_dir = os.path.join(sp, 'nvidia')
            if os.path.exists(nvidia_dir):
                for root, dirs, files in os.walk(nvidia_dir):
                    if 'bin' in dirs:
                        bin_path = os.path.join(root, 'bin')
                        try:
                            os.add_dll_directory(bin_path)
                            os.environ['PATH'] = bin_path + os.pathsep + os.environ['PATH']
                        except Exception:
                            pass
    except Exception as e:
        # 此时 logging 可能还没配置，直接忽略或 print
        pass

add_nvidia_paths()

from llama_cpp import Llama

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class SafetyGuard:
    """安全守卫：负责判断路径和文件是否安全"""
    
    # 禁止删除的关键系统文件（黑名单）
    FORBIDDEN_FILES = {
        "kernel32.dll", "ntoskrnl.exe", "hal.dll", "bootmgr", "pagefile.sys", 
        "swapfile.sys", "hiberfil.sys", "registry.sys", "explorer.exe"
    }

    # 必须跳过的系统目录（白名单之外的区域）
    # 注意：我们采用“仅扫描允许区域”的策略，但这里作为双重保险
    SKIP_DIRS = {
        r"C:\Windows",
        r"C:\Program Files",
        r"C:\Program Files (x86)",
        r"C:\$Recycle.Bin",
        r"C:\System Volume Information"
    }

    @staticmethod
    def is_system_critical(file_path: str) -> bool:
        """检查文件是否为系统关键文件"""
        filename = os.path.basename(file_path).lower()
        if filename in SafetyGuard.FORBIDDEN_FILES:
            return True
        return False

    @staticmethod
    def is_safe_path_to_scan(path: str) -> bool:
        """检查目录是否允许扫描"""
        # 规范化路径
        norm_path = os.path.normpath(path)
        
        # 检查是否在跳过列表中
        for skip in SafetyGuard.SKIP_DIRS:
            if norm_path.startswith(os.path.normpath(skip)):
                return False
        return True

class Scanner:
    """扫描器：负责扫描大文件"""
    
    def __init__(self, min_size_mb: int = 100):
        self.min_size_bytes = min_size_mb * 1024 * 1024
        self.scan_roots = [
            os.path.expanduser("~"), # C:\Users\Current
            r"C:\ProgramData"
        ]
        # 添加 C 盘根目录下的非系统文件夹（需要小心处理）
        # 简单起见，我们主要扫描用户目录和 ProgramData，以及用户指定的其他目录

    def scan(self, custom_path: str = None) -> List[Dict]:
        """
        扫描指定路径或默认路径下的大文件
        """
        results = []
        paths_to_scan = [custom_path] if custom_path else self.scan_roots

        for root_dir in paths_to_scan:
            if not os.path.exists(root_dir):
                continue

            logger.info(f"开始扫描: {root_dir}")
            for dirpath, dirnames, filenames in os.walk(root_dir):
                # 过滤掉系统目录
                if not SafetyGuard.is_safe_path_to_scan(dirpath):
                    # 修改 dirnames 列表以阻止 os.walk 进入该目录
                    dirnames[:] = [] 
                    continue

                for f in filenames:
                    # 安全检查
                    if SafetyGuard.is_system_critical(f):
                        continue

                    full_path = os.path.join(dirpath, f)
                    try:
                        size = os.path.getsize(full_path)
                        if size > self.min_size_bytes:
                            results.append({
                                "path": full_path,
                                "size": size,
                                "size_mb": round(size / (1024 * 1024), 2),
                                "name": f
                            })
                    except OSError:
                        # 忽略无法访问的文件
                        continue
        
        return results

    def export_scan_results(self, scan_results, target_folder="."):
        """
        将扫描结果导出为 CSV 文件，方便人工复核或发送给高级模型。
        """
        # 生成带时间戳的文件名，如: cleanup_report_20251223_143000.csv
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"cleanup_report_{timestamp}.csv"
        filepath = os.path.join(target_folder, filename)

        try:
            # encoding='utf-8-sig' 是为了让 Excel 打开中文不乱码
            with open(filepath, mode='w', newline='', encoding='utf-8-sig') as file:
                writer = csv.writer(file)
                
                # 写入表头
                writer.writerow(["风险等级", "建议操作", "文件大小(MB)", "文件路径", "AI/规则判断理由"])

                # 写入每一行数据
                for item in scan_results:
                    # 将 Risk Level 翻译成人话
                    risk_level = item.get('risk_level', 10)
                    risk_text = f"安全 (Risk {risk_level})" if risk_level < 3 else f"高危 (Risk {risk_level})"
                    if risk_level == -1: risk_text = "系统保护 (Risk -1)"
                    
                    # safe=True 意味着建议删除
                    is_safe = item.get('safe', False)
                    action_text = "建议删除" if is_safe else "保留"
                    
                    writer.writerow([
                        risk_text,
                        action_text,
                        f"{item['size_mb']:.2f}",
                        item['path'],
                        item.get('reason', 'N/A')
                    ])
                    
            return True, filepath
        except Exception as e:
            return False, str(e)

def extract_and_parse_json(ai_output_text):
    """
    一个容错率极高的 JSON 解析器,专门应对 AI 的胡言乱语和格式错误。
    """
    try:
        # 1. 预处理：去掉可能存在的 Markdown 代码块标记
        text = re.sub(r'```json\s*', '', ai_output_text)
        text = re.sub(r'```', '', text)
        
        # 2. 正则提取：寻找最外层的 {}
        # 贪婪匹配，防止里面嵌套括号导致匹配不全
        match = re.search(r'\{.*\}', text, re.DOTALL)
        if not match:
            return None
            
        json_str = match.group(0)

        # 3. 尝试 A 计划：标准 JSON 解析
        try:
            return json.loads(json_str)
        except json.JSONDecodeError:
            pass # A计划失败，进入B计划

        # 4. 尝试 B 计划：修复常见的 JSON 错误
        # 错误 1: AI 用了单引号 (Python dict) 而不是双引号 (JSON)
        # 错误 2: Windows 路径的反斜杠没转义
        
        # 简单的单引号转双引号 (这步有风险，但对简单 JSON 有效)
        # 更好的办法是用 ast.literal_eval 处理 Python 风格的字典
        try:
            # ast.literal_eval 能完美解析 {'key': 'value'} 这种 Python 格式
            return ast.literal_eval(json_str)
        except (ValueError, SyntaxError):
            pass # B计划失败，进入C计划

        # 5. 尝试 C 计划：暴力清洗反斜杠 (针对 Windows 路径问题)
        # 将所有单斜杠替换为双斜杠，再试一次
        try:
            # 这行正则的意思是：把所有反斜杠都变成双反斜杠
            clean_str = json_str.replace('\\', '\\\\')
            return json.loads(clean_str)
        except:
            pass
            
        return None

    except Exception as e:
        logger.error(f"Deep Parse Error: {e}")
        return None

class AIAnalyzer:
    """AI 分析器：使用本地 LLM 分析文件用途"""

    def __init__(self, model_filename: str = "qwen2.5-1.5b-instruct-q4_k_m.gguf"):
        self.model_path = self._get_model_path(model_filename)
        self.llm = None
        if self.model_path and os.path.exists(self.model_path):
            try:
                # n_ctx=2048 对于文件分析通常足够
                # n_gpu_layers=-1 尝试将所有层卸载到 GPU
                self.llm = Llama(model_path=self.model_path, n_ctx=2048, n_gpu_layers=-1, verbose=True)
                logger.info(f"模型加载成功: {self.model_path}")
            except Exception as e:
                logger.error(f"模型加载失败 (尝试 GPU): {e}")
                # 如果 GPU 加载失败，尝试回退到 CPU
                try:
                    logger.info("尝试回退到 CPU 模式...")
                    self.llm = Llama(model_path=self.model_path, n_ctx=2048, n_gpu_layers=0, verbose=False)
                    logger.info("CPU 模式模型加载成功")
                except Exception as e2:
                    logger.error(f"模型加载完全失败: {e2}")
        else:
            logger.warning(f"未找到模型文件: {self.model_path}")

    def _get_model_path(self, model_filename: str) -> str:
        """获取模型绝对路径，兼容 PyInstaller 打包环境"""
        if getattr(sys, 'frozen', False):
            # 打包后的运行环境
            base_path = sys._MEIPASS
        else:
            # 开发环境
            base_path = os.path.dirname(os.path.abspath(__file__))
        
        # 假设模型总是在 models 子目录下 (打包时需配置 --add-data "models/...;models")
        return os.path.join(base_path, "models", model_filename)

    def _check_file_age(self, file_path, days=7):
        try:
            import time
            mtime = os.path.getmtime(file_path)
            return (time.time() - mtime) > days * 86400
        except:
            return False
    
    def _is_safe_path(self, path):
        p = path.lower()
        return any(k in p for k in ['temp', 'cache', 'log', 'download'])
    
    def _is_user_path(self, path):
        p = path.lower()
        return any(k in p for k in ['desktop', 'documents', 'pictures'])
    
    def _has_rescue(self, path):
        p = path.lower()
        return any(k in p for k in ['cache','temp','update','download','install','pending'])

    def _check_whitelist(self, file_info):
        path, name = file_info['path'], file_info['name']
        ext = os.path.splitext(name)[1].lower()
        
        if ext in ['.tmp','.chk','.dmp']:
            return {"safe":True, "risk_level":0, "description":"临时", "reason":"垃圾"}
        if ext=='.log' and self._is_safe_path(path) and self._check_file_age(path,7):
            return {"safe":True, "risk_level":1, "description":"旧日志", "reason":"7天+"}
        if ext in ['.bak','.old'] and self._is_safe_path(path) and not self._is_user_path(path):
            return {"safe":True, "risk_level":1, "description":"备份", "reason":"临时"}
        if 'prefetch' in path.lower():
            return {"safe":True, "risk_level":0, "description":"缓存", "reason":"Prefetch"}
        return None

    def _check_blacklist(self, file_info):
        name, path = file_info['name'].lower(), os.path.normpath(file_info['path']).lower()
        
        # 0. 关键系统文件绝对禁止
        if name in ['ntoskrnl.exe','kernel32.dll','explorer.exe','winlogon.exe']:
            return True

        # 1. 现有的系统目录保护
        # 排除 Windows 目录（除非是 Temp）
        if "\\windows\\" in path and "\\temp\\" not in path:
            return True
        # 排除 Program Files
        if "\\program files" in path:
            return True
        # 排除其他系统敏感目录
        if "system volume information" in path or "$recycle.bin" in path:
            return True
            
        # 2. 【新增】ProgramData 里的高危禁区
        critical_paths = [
            "\\microsoft\\windows defender",  # 杀毒软件核心
            "\\microsoft\\visualstudio\\packages", # VS 安装源 (防止无法修复)
            "\\microsoft\\search\\data",       # Windows 搜索索引 (删了会重建，很卡)
            "\\package cache",               # Visual C++ / .NET 安装缓存 (删了无法卸载/修复)
            "\\microsoft\\windows\\start menu" # 开始菜单快捷方式
        ]
        
        for critical in critical_paths:
            if critical in path:
                return True
                
        return False

    def _safety_fix(self, file_info, ai_result):
        ext = os.path.splitext(file_info['name'])[1].lower()
        if ext in ['.exe','.dll','.sys','.driver'] and not self._has_rescue(file_info['path']):
            return {"safe":False,"risk_level":10,"description":ai_result.get("description","程序"),"reason":"安全保护"}
        return ai_result

    def analyze_file(self, file_info):
        if self._check_blacklist(file_info):
            return {"safe":False,"risk_level":-1,"description":"系统","reason":"保护"}
        wl=self._check_whitelist(file_info)
        if wl: return wl
        if not self.llm:
            return {"safe":False,"risk_level":10,"description":"AI未加载","reason":"无法分析"}
        
        # 强制JSON输出的系统提示词 - 使用超强约束
        sp = """直接输出JSON,无需任何解释。
格式: {"safe":true/false,"risk_level":数字0-10,"description":"类型","reason":"原因"}
规则:
- Cache/Temp/updater/installer/pip/npm路径 -> safe:true, risk_level:0-2
- 非缓存区exe/dll/sys -> safe:false, risk_level:8-10
- 只输出一行JSON,不要换行和注释"""
        
        up = f"路径:{file_info['path']}\n文件:{file_info['name']}\n大小:{file_info['size_mb']}MB"
        try:
            output = self.llm.create_chat_completion(
                messages=[{"role":"system","content":sp},{"role":"user","content":up}],
                temperature=0.1, 
                max_tokens=100)  # 限制输出长度，防止废话
            response = output['choices'][0]['message']['content']
            
            # 使用新的强大 JSON 解析器
            parsed_data = extract_and_parse_json(response)
            
            if parsed_data:
                # 成功解析！标准化类型
                try:
                    parsed_data['risk_level'] = int(parsed_data.get('risk_level', 5))
                except (ValueError, TypeError):
                    parsed_data['risk_level'] = 5
                
                # 确保 safe 是布尔值
                if isinstance(parsed_data.get('safe'), str):
                    parsed_data['safe'] = parsed_data['safe'].lower() in ['true', '1', 'yes']
                
                return self._safety_fix(file_info, parsed_data)
            else:
                # 彻底失败，使用正则强行提取关键字段作为最后的挣扎
                reason_match = re.search(r'"reason":\s*"(.*?)"', response)
                reason = reason_match.group(1) if reason_match else "AI解析失败，但建议人工检查"
                logger.error(f"JSON 解析失败，原始输出: {response[:200]}")
                return {"safe": False, "risk_level": 5, "description": "JSON解析错误", "reason": f"格式错误: {reason}"}
        except Exception as e:
            return {"safe": False, "risk_level": 5, "description": "出错", "reason": str(e)}

if __name__ == "__main__":
    # 简单测试
    scanner = Scanner()
    print("正在扫描...")
    files = scanner.scan()
    print(f"扫描到 {len(files)} 个大文件")
    
    if files:
        analyzer = AIAnalyzer()
        if analyzer.llm:
            print(f"正在分析第一个文件: {files[0]['path']}")
            analysis = analyzer.analyze_file(files[0])
            print(json.dumps(analysis, indent=2, ensure_ascii=False))
