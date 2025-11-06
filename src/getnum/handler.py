"""GetNum 处理模块"""

import re
import time
from typing import Optional
from playwright.sync_api import Page

from ..utils.logger import setup_logger

logger = setup_logger(__name__)


class GetNumHandler:
    """GetNum.com 操作处理类"""
    
    def __init__(self, page: Page, username: str = "admin", password: str = "admin"):
        """
        初始化 GetNum 处理器
        
        Args:
            page: Playwright Page 对象
            username: GetNum 登录用户名，默认为 admin
            password: GetNum 登录密码，默认为 admin
        """
        self.page = page
        self.username = username
        self.password = password
        self.phone_number: Optional[str] = None
        
    def open_website(self) -> None:
        """打开 getnum.com 网站"""
        logger.info("正在打开 getnum.com...")
        try:
            self.page.goto("https://www.getnum.com", wait_until="networkidle", timeout=30000)
            logger.info("getnum.com 打开成功")
            time.sleep(2)  # 等待页面加载
        except Exception as e:
            logger.error(f"打开 getnum.com 失败: {e}")
            raise
    
    def login(self) -> None:
        """
        使用账号密码登录 getnum.com
        
        TODO: 需要补充以下元素的 XPath 或选择器：
        - 用户名输入框
        - 密码输入框
        - 登录按钮
        """
        logger.info(f"正在登录 getnum.com，用户名: {self.username}")
        try:
            # TODO: 补充用户名输入框的 XPath
            username_input_xpath = "TODO: 用户名输入框 XPath"
            username_input = self.page.wait_for_selector(username_input_xpath, timeout=10000)
            username_input.fill(self.username)
            logger.info("已输入用户名")
            
            time.sleep(1)
            
            # TODO: 补充密码输入框的 XPath
            password_input_xpath = "TODO: 密码输入框 XPath"
            password_input = self.page.wait_for_selector(password_input_xpath, timeout=10000)
            password_input.fill(self.password)
            logger.info("已输入密码")
            
            time.sleep(1)
            
            # TODO: 补充登录按钮的 XPath
            login_button_xpath = "TODO: 登录按钮 XPath"
            login_button = self.page.wait_for_selector(login_button_xpath, timeout=10000)
            login_button.click()
            logger.info("已点击登录按钮")
            
            # 等待登录完成
            time.sleep(3)
            
            # TODO: 可以添加登录成功的检测逻辑
            logger.info("登录 getnum.com 完成")
            
        except Exception as e:
            logger.error(f"登录 getnum.com 失败: {e}")
            raise
    
    def click_get_number(self) -> None:
        """
        点击"取号"按钮
        
        TODO: 需要补充"取号"按钮的 XPath 或选择器
        """
        logger.info("正在点击取号按钮...")
        try:
            # TODO: 补充"取号"按钮的 XPath
            get_number_button_xpath = "TODO: 取号按钮 XPath"
            get_number_button = self.page.wait_for_selector(get_number_button_xpath, timeout=10000)
            get_number_button.click()
            logger.info("已点击取号按钮")
            time.sleep(1)
        except Exception as e:
            logger.error(f"点击取号按钮失败: {e}")
            raise
    
    def wait_and_get_phone_number(self, wait_seconds: int = 10) -> str:
        """
        等待指定时间后从表格中获取手机号
        
        Args:
            wait_seconds: 等待时间（秒），默认为 10 秒
        
        Returns:
            11 位手机号字符串
        
        TODO: 需要补充表格中手机号元素的 XPath 或选择器
        """
        logger.info(f"等待 {wait_seconds} 秒后获取手机号...")
        time.sleep(wait_seconds)
        
        try:
            # TODO: 补充表格中手机号元素的 XPath
            # 手机号通常是 11 位数字，可以通过正则表达式匹配
            phone_cell_xpath = "TODO: 表格中手机号单元格 XPath"
            
            # 尝试多种方式获取手机号
            # 方式1: 直接通过 XPath 获取
            phone_element = self.page.wait_for_selector(phone_cell_xpath, timeout=10000)
            phone_text = phone_element.inner_text().strip()
            
            # 从文本中提取 11 位数字
            phone_match = re.search(r'\d{11}', phone_text)
            if phone_match:
                self.phone_number = phone_match.group()
                logger.info(f"获取到手机号: {self.phone_number}")
                return self.phone_number
            
            # 方式2: 如果方式1失败，尝试获取整个表格内容
            # TODO: 补充表格的 XPath
            table_xpath = "TODO: 表格 XPath"
            table_text = self.page.locator(table_xpath).inner_text()
            phone_match = re.search(r'\d{11}', table_text)
            if phone_match:
                self.phone_number = phone_match.group()
                logger.info(f"从表格中获取到手机号: {self.phone_number}")
                return self.phone_number
            
            raise Exception("未能从表格中提取到 11 位手机号")
            
        except Exception as e:
            logger.error(f"获取手机号失败: {e}")
            raise
    
    def wait_for_verification_code(self, timeout: int = 200) -> Optional[str]:
        """
        等待表格中出现验证码（6位数字）
        
        Args:
            timeout: 超时时间（秒），默认为 200 秒
        
        Returns:
            6 位验证码字符串，如果超时则返回 None
        
        TODO: 需要补充表格中验证码元素的 XPath 或选择器
        """
        if not self.phone_number:
            raise Exception("请先获取手机号")
        
        logger.info(f"等待验证码出现，超时时间: {timeout} 秒...")
        start_time = time.time()
        check_interval = 2  # 每 2 秒检查一次
        
        try:
            # TODO: 补充表格中验证码元素的 XPath
            # 验证码通常是 6 位数字
            code_cell_xpath = "TODO: 表格中验证码单元格 XPath"
            
            while time.time() - start_time < timeout:
                try:
                    # 尝试获取验证码元素
                    code_element = self.page.query_selector(code_cell_xpath)
                    
                    if code_element:
                        code_text = code_element.inner_text().strip()
                        # 从文本中提取 6 位数字
                        code_match = re.search(r'\d{6}', code_text)
                        if code_match:
                            verification_code = code_match.group()
                            logger.info(f"获取到验证码: {verification_code}")
                            return verification_code
                    
                    # 如果直接获取失败，尝试从整个表格中查找
                    # TODO: 补充表格的 XPath
                    table_xpath = "TODO: 表格 XPath"
                    table_element = self.page.query_selector(table_xpath)
                    if table_element:
                        table_text = table_element.inner_text()
                        # 查找与当前手机号相关的验证码（可能需要根据实际表格结构调整）
                        # 这里假设验证码在手机号附近
                        code_match = re.search(r'\d{6}', table_text)
                        if code_match:
                            verification_code = code_match.group()
                            logger.info(f"从表格中获取到验证码: {verification_code}")
                            return verification_code
                    
                except Exception as e:
                    logger.debug(f"检查验证码时出错（继续等待）: {e}")
                
                # 等待一段时间后再次检查
                time.sleep(check_interval)
                elapsed = int(time.time() - start_time)
                if elapsed % 10 == 0:  # 每 10 秒打印一次进度
                    logger.info(f"等待验证码中... 已等待 {elapsed} 秒")
            
            logger.warning(f"等待验证码超时（{timeout} 秒）")
            return None
            
        except Exception as e:
            logger.error(f"等待验证码时出错: {e}")
            return None

