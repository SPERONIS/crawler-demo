"""AdsPower 浏览器管理模块"""

import time
import requests
from typing import Optional
from playwright.sync_api import Browser, BrowserContext, Page, sync_playwright, Playwright

from ..utils.logger import setup_logger

logger = setup_logger(__name__)


class AdsPowerBrowser:
    """AdsPower 指纹浏览器管理类"""
    
    def __init__(
        self,
        api_url: str = "http://localhost:50325",
        profile_id: Optional[str] = None,
        profile_no: Optional[str] = None
    ):
        """
        初始化 AdsPower 浏览器管理器
        
        Args:
            api_url: AdsPower API 地址，默认为本地地址
            profile_id: 环境ID（必需），创建环境成功后生成的唯一ID
            profile_no: 环境编号（可选），如果已传递环境ID则优先用环境ID
        """
        self.api_url = api_url
        self.profile_id = profile_id
        self.profile_no = profile_no
        self.playwright: Optional[Playwright] = None
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.debug_port: Optional[str] = None
        self.ws_endpoint: Optional[str] = None
        self.browser_data: Optional[dict] = None
        
    def start_browser(self) -> dict:
        """
        通过 AdsPower API V2 启动浏览器实例
        
        根据 AdsPower API V2 文档: https://localapi-doc-zh.adspower.net/docs/qi-dong-liu-lan-qi-V2
        
        Returns:
            包含浏览器信息的字典，包括 ws_endpoint 或 debug_port
        """
        logger.info("正在通过 AdsPower API V2 启动浏览器...")
        
        # AdsPower API V2 启动浏览器的接口: POST /api/v2/browser-profile/start
        url = f"{self.api_url}/api/v2/browser-profile/start"
        
        # 构建请求数据（只使用必需的 profile_id）
        request_data = {}
        if self.profile_id:
            request_data["profile_id"] = self.profile_id
        elif self.profile_no:
            request_data["profile_no"] = self.profile_no
        else:
            raise ValueError("必须提供 profile_id 或 profile_no 参数")
        
        # 设置请求头
        headers = {
            'Content-Type': 'application/x-www-form-urlencoded'
        }
        
        try:
            logger.info(f"请求 URL: {url}, 数据: {request_data}")
            # 使用 data 参数发送 application/x-www-form-urlencoded 格式
            response = requests.post(url, data=request_data, headers=headers, timeout=30)
            
            # 检查响应内容是否为空
            if not response.text:
                error_msg = "AdsPower API 返回空响应"
                logger.error(error_msg)
                raise Exception(error_msg)
            
            # 尝试解析 JSON（即使状态码是 503，也可能包含有效数据）
            try:
                result = response.json()
            except ValueError as e:
                # 如果是 503 错误，提供更详细的错误信息
                if response.status_code == 503:
                    error_msg = (
                        "AdsPower 服务不可用 (503)。可能的原因：\n"
                        "1. AdsPower 应用程序未启动\n"
                        "2. 浏览器实例已经在运行，请先关闭\n"
                        "3. AdsPower 服务异常，请检查服务状态\n"
                        f"响应内容: {response.text[:500]}"
                    )
                    logger.error(error_msg)
                    raise Exception(error_msg) from e
                else:
                    error_msg = f"AdsPower API 返回的不是有效的 JSON 格式。响应内容: {response.text[:500]}"
                    logger.error(error_msg)
                    logger.debug(f"完整响应: {response.text}")
                    raise Exception(error_msg) from e
            
            logger.info(f"API 返回结果: {result}")
            
            # 检查 HTTP 状态码（对于非 503 的错误）
            # 注意：即使状态码是 503，如果 JSON 解析成功且 code=0，仍然可以继续
            if response.status_code != 200 and response.status_code != 503:
                response.raise_for_status()
            
            # 如果状态码是 503，但响应是有效的 JSON，检查是否包含错误信息
            if response.status_code == 503:
                # 如果 JSON 中的 code 不是 0，说明确实是错误
                if result.get("code") != 0:
                    error_msg = (
                        "AdsPower 服务不可用 (503)。可能的原因：\n"
                        "1. AdsPower 应用程序未启动\n"
                        "2. 浏览器实例已经在运行，请先关闭\n"
                        "3. AdsPower 服务异常，请检查服务状态\n"
                        f"API 错误信息: {result.get('msg', '未知错误')}"
                    )
                    logger.error(error_msg)
                    raise Exception(error_msg)
                else:
                    # 状态码是 503，但 code=0，说明浏览器可能已经在运行
                    logger.warning("收到 503 状态码，但 API 返回 code=0，浏览器可能已经在运行")
           
            
            # 根据文档，code=0 表示成功
            if result.get("code") == 0:
                data = result.get("data", {})
                self.browser_data = data
                
                # 根据文档，返回数据结构为:
                # {
                #   "ws": {
                #     "puppeteer": "ws://127.0.0.1:xxxx/devtools/browser/xxxxxx"
                #   },
                #   "debug_port": "xxxx"
                # }
                ws_data = data.get("ws", {})
                ws_endpoint = ws_data.get("puppeteer")
                
                if ws_endpoint:
                    self.ws_endpoint = ws_endpoint
                    # debug_port 是字符串类型
                    self.debug_port = data.get("debug_port", "")
                    logger.info(f"浏览器启动成功")
                    logger.info(f"  WebSocket 端点: {ws_endpoint}")
                    if self.debug_port:
                        logger.info(f"  调试端口: {self.debug_port}")
                    return data
                else:
                    # 如果没有 puppeteer 端点，尝试使用 debug_port
                    debug_port = data.get("debug_port")
                    if debug_port:
                        self.debug_port = str(debug_port)
                        logger.warning(f"未找到 WebSocket 端点，使用调试端口: {debug_port}")
                        return data
                    else:
                        raise Exception("AdsPower API 返回的数据中未找到连接信息（ws.puppeteer 或 debug_port）")
            else:
                error_msg = result.get("msg", "未知错误")
                error_code = result.get("code", -1)
                logger.error(f"启动浏览器失败 (code={error_code}): {error_msg}")
                raise Exception(f"AdsPower API 错误 (code={error_code}): {error_msg}")
                
        except requests.exceptions.Timeout:
            error_msg = "请求 AdsPower API 超时，请检查 AdsPower 服务是否正常运行"
            logger.error(error_msg)
            raise Exception(error_msg)
        except requests.exceptions.ConnectionError:
            error_msg = (
                "无法连接到 AdsPower API。请确保：\n"
                "1. AdsPower 应用程序已启动\n"
                "2. API 地址正确（默认: http://local.adspower.net:50325）"
            )
            logger.error(error_msg)
            raise Exception(error_msg)
        except requests.exceptions.JSONDecodeError as e:
            error_msg = f"解析 AdsPower API 响应失败: {e}"
            logger.error(error_msg)
            raise Exception(error_msg) from e
        except requests.exceptions.RequestException as e:
            logger.error(f"请求 AdsPower API 失败: {e}")
            raise Exception(f"无法连接到 AdsPower API: {e}")
    
    def get_debug_port(self) -> Optional[str]:
        """
        获取浏览器调试端口
        
        Returns:
            调试端口号（字符串类型）
        """
        return self.debug_port
    
    def connect_playwright(self) -> tuple[Browser, BrowserContext, Page]:
        """
        使用 Playwright 连接到已启动的 AdsPower 浏览器
        
        Returns:
            (browser, context, page) 元组
        """
        logger.info("正在连接 Playwright 到浏览器...")
        
        if not self.ws_endpoint and not self.debug_port:
            raise Exception("浏览器未启动，请先调用 start_browser()")
        
        self.playwright = sync_playwright().start()
        
        try:
            # 优先使用 WebSocket 端点连接（AdsPower 的标准方式）
            if self.ws_endpoint:
                logger.info(f"使用 WebSocket 端点连接: {self.ws_endpoint}")
                # connect_over_cdp 接受 ws:// 或 http:// 格式的端点
                # 如果是 ws:// 格式，直接使用；如果是 http://，需要转换为 ws://
                if self.ws_endpoint.startswith("ws://"):
                    endpoint = self.ws_endpoint
                elif self.ws_endpoint.startswith("http://"):
                    endpoint = self.ws_endpoint.replace("http://", "ws://")
                else:
                    endpoint = f"ws://{self.ws_endpoint}"
                
                self.browser = self.playwright.chromium.connect_over_cdp(endpoint)
            elif self.debug_port:
                # 备用方案：使用调试端口
                logger.info(f"使用调试端口连接: {self.debug_port}")
                browser_endpoint = f"http://127.0.0.1:{self.debug_port}"
                self.browser = self.playwright.chromium.connect_over_cdp(browser_endpoint)
            else:
                raise Exception("无法确定浏览器连接方式")
            
            # 获取或创建上下文
            contexts = self.browser.contexts
            if contexts:
                self.context = contexts[0]
            else:
                self.context = self.browser.new_context()
            
            # 获取或创建页面
            pages = self.context.pages
            if pages:
                page = pages[0]
            else:
                page = self.context.new_page()
            
            logger.info("Playwright 连接成功")
            return self.browser, self.context, page
            
        except Exception as e:
            logger.error(f"连接 Playwright 失败: {e}")
            # 如果 CDP 连接失败，尝试直接启动浏览器（备用方案）
            # 注意：这个备用方案可能无法连接到 AdsPower 启动的浏览器实例
            logger.warning("CDP 连接失败，但这不是 AdsPower 的标准连接方式")
            raise Exception(f"无法连接到 AdsPower 浏览器: {e}")
    
    def close_browser(self) -> None:
        """
        关闭浏览器实例
        """
        logger.info("正在关闭浏览器...")
        
        try:
            # 检查属性是否存在再关闭
            if hasattr(self, 'context') and self.context:
                try:
                    self.context.close()
                except Exception as e:
                    logger.warning(f"关闭 context 时出错: {e}")
            
            if hasattr(self, 'browser') and self.browser:
                try:
                    self.browser.close()
                except Exception as e:
                    logger.warning(f"关闭 browser 时出错: {e}")
            
            if hasattr(self, 'playwright') and self.playwright:
                try:
                    self.playwright.stop()
                except Exception as e:
                    logger.warning(f"停止 playwright 时出错: {e}")
            
            # 通过 AdsPower API 关闭浏览器
            # 注意：这里使用 V1 API，因为 V2 关闭接口可能不同
            if self.profile_id or self.profile_no:
                url = f"{self.api_url}/api/v1/browser/stop"
                params = {}
                if self.profile_id:
                    # V1 API 使用 user_id 参数
                    params["user_id"] = self.profile_id
                elif self.profile_no:
                    # V1 API 使用 serial_number 参数
                    params["serial_number"] = self.profile_no
                
                try:
                    response = requests.get(url, params=params, timeout=10)
                    if response.status_code == 200:
                        logger.info("通过 AdsPower API 关闭浏览器成功")
                except Exception as e:
                    logger.warning(f"通过 AdsPower API 关闭浏览器失败: {e}")
            
            logger.info("浏览器已关闭")
            
        except Exception as e:
            logger.error(f"关闭浏览器时出错: {e}")

