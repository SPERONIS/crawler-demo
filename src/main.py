"""主程序入口"""

import sys
from typing import Optional

# 使用相对导入（作为 src 包的一部分）
from .browser import AdsPowerBrowser
from .xiaohongshu import XiaohongshuLogin
from .getnum import GetNumHandler
from .utils.logger import setup_logger

logger = setup_logger(__name__)


def main():
    """主函数：协调各模块执行登录流程"""
    ads_power: Optional[AdsPowerBrowser] = None
    xhs_page = None
    getnum_page = None
    
    try:
        # 初始化 AdsPower 浏览器管理器
        logger.info("=" * 50)
        logger.info("开始小红书自动化登录流程")
        logger.info("=" * 50)
        
        # TODO: 根据实际情况配置 AdsPower 参数
        ads_power = AdsPowerBrowser(
            api_url="http://localhost:50325",  # AdsPower API 地址
            profile_id="k16gkirg",  # 环境ID（必需），创建环境成功后生成的唯一ID
            profile_no=None  # 环境编号（可选），如果已传递环境ID则优先用环境ID
        )
        
        # 启动浏览器
        browser_info = ads_power.start_browser()
        browser, context, xhs_page = ads_power.connect_playwright()
        
        logger.info("浏览器启动成功")
        
        # 创建小红书登录处理器
        xhs_login = XiaohongshuLogin(xhs_page)
        
        # 打开小红书网站
        xhs_login.open_website()
        
        # 检测登录窗口
        if not xhs_login.detect_login_window():
            logger.error("未检测到登录窗口，程序退出")
            return
        
        # 选择手机号登录方式
        xhs_login.select_phone_login()
        
        # 创建 getnum.com 的新标签页
        getnum_page = context.new_page()
        getnum_handler = GetNumHandler(getnum_page)
        
        # 打开 getnum.com 并登录
        getnum_handler.open_website()
        getnum_handler.login()
        
        # 重试机制：如果 200 秒内未获取到验证码，重新取号
        max_retries = 10  # 最大重试次数
        retry_count = 0
        login_success = False
        
        while retry_count < max_retries and not login_success:
            try:
                logger.info(f"\n{'=' * 50}")
                logger.info(f"第 {retry_count + 1} 次尝试登录")
                logger.info(f"{'=' * 50}\n")
                
                # 切换到 getnum.com 标签页
                getnum_page.bring_to_front()
                
                # 点击取号
                getnum_handler.click_get_number()
                
                # 等待并获取手机号
                phone_number = getnum_handler.wait_and_get_phone_number(wait_seconds=10)
                logger.info(f"获取到手机号: {phone_number}")
                
                # 切换到小红书标签页
                xhs_page.bring_to_front()
                
                # 输入手机号
                xhs_login.input_phone_number(phone_number)
                
                # 点击获取验证码
                xhs_login.click_get_code()
                
                # 切换到 getnum.com 标签页等待验证码
                getnum_page.bring_to_front()
                
                # 等待验证码（最多 200 秒）
                verification_code = getnum_handler.wait_for_verification_code(timeout=200)
                
                if not verification_code:
                    logger.warning("获取验证码超时，准备重试...")
                    retry_count += 1
                    continue
                
                logger.info(f"获取到验证码: {verification_code}")
                
                # 切换到小红书标签页
                xhs_page.bring_to_front()
                
                # 输入验证码
                xhs_login.input_verification_code(verification_code)
                
                # 点击登录
                xhs_login.click_login()
                
                # 检查登录是否成功
                login_success = xhs_login.check_login_success()
                
                if login_success:
                    logger.info("\n" + "=" * 50)
                    logger.info("登录成功！")
                    logger.info("=" * 50)
                    break
                else:
                    logger.warning("登录可能失败，准备重试...")
                    retry_count += 1
                    
            except Exception as e:
                logger.error(f"登录过程中出错: {e}")
                retry_count += 1
                if retry_count < max_retries:
                    logger.info(f"准备进行第 {retry_count + 1} 次重试...")
                else:
                    logger.error("已达到最大重试次数，登录失败")
        
        if not login_success:
            logger.error("\n" + "=" * 50)
            logger.error("登录失败，已达到最大重试次数")
            logger.error("=" * 50)
            sys.exit(1)
        
        # 登录成功，保持浏览器打开（根据需求可以关闭）
        logger.info("登录完成，浏览器将保持打开状态")
        logger.info("按 Ctrl+C 退出程序")
        
        # 保持程序运行，直到用户中断
        try:
            import time
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            logger.info("用户中断程序")
        
    except Exception as e:
        logger.error(f"程序执行出错: {e}", exc_info=True)
        sys.exit(1)
        
    finally:
        # 清理资源
        if ads_power:
            try:
                ads_power.close_browser()
            except Exception as e:
                logger.error(f"关闭浏览器时出错: {e}")


if __name__ == "__main__":
    main()

