#!/usr/bin/env python3
"""
自动关机管理器 - Auto Shutdown Manager

用于自动管理云端实例的定时关机功能，支持多个实例设置不同的延迟时间，
倒计时同时开始，时间到后串行执行关机操作。
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import threading
import time
import queue


def open_browser(url):
    """打开浏览器并访问指定URL"""
    chrome_options = Options()
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

    browser = webdriver.Chrome(options=chrome_options)
    browser.get(url)
    return browser


def check_target_elements(browser):
    """检查并获取所有实例卡片元素"""
    target_class = "ant-col ant-col-xs-12 ant-col-sm-12 ant-col-md-12 ant-col-lg-12 ant-col-xl-8 ant-col-xxl-6 css-var-r1"
    elements = browser.find_elements(By.CSS_SELECTOR, f"div.{target_class.replace(' ', '.')}")
    return elements


def get_instance_info(card):
    """从实例卡片中提取名称和ID信息"""
    try:
        name = card.find_element(By.CSS_SELECTOR, 'span.overflow-ellipsis').text
    except Exception:
        name = "未知名称"
    try:
        instance_id = card.find_element(By.XPATH, ".//span[contains(text(), 'ID：')]/following-sibling::span[1]").text
    except Exception:
        instance_id = "未知ID"
    return {"name": name, "id": instance_id, "element": card}


def shutdown_instance_sync(browser, card, name, instance_id):
    """同步执行单个实例的关机操作"""
    try:
        print(f"[{name}] 1. 查找更多按钮...")
        more_btn = card.find_element(By.CSS_SELECTOR, 'button.ant-dropdown-trigger')
        print(f"[{name}] 2. 滚动到更多按钮...")
        browser.execute_script("arguments[0].scrollIntoView({block: 'center'});", more_btn)
        time.sleep(0.3)

        print(f"[{name}] 3. 点击更多按钮...")
        more_btn.click()
        time.sleep(0.8)

        print(f"[{name}] 4. 查找关机选项...")
        shutdown_btns = browser.find_elements(By.XPATH, "//li[contains(text(), '关机')]")
        if not shutdown_btns:
            shutdown_btns = browser.find_elements(By.CSS_SELECTOR, "ul.ant-dropdown-menu li")
            shutdown_btns = [b for b in shutdown_btns if '关机' in b.text]
        
        if not shutdown_btns:
            raise Exception("未找到关机按钮")
        
        shutdown_btn = shutdown_btns[0]
        print(f"[{name}] 5. 点击关机按钮...")
        shutdown_btn.click()
        time.sleep(0.5)

        print(f"[{name}] 6. 查找确认按钮...")
        confirm_btn = WebDriverWait(browser, 5).until(
            EC.element_to_be_clickable((By.ID, "modal_stop_btn"))
        )
        print(f"[{name}] 7. 点击确认按钮...")
        browser.execute_script("arguments[0].click();", confirm_btn)
        print(f"✅ [{name} | {instance_id}] 关机指令已发送")

        print(f"[{name}] 8. 等待页面刷新并检查状态...")
        max_wait = 60
        for i in range(max_wait):
            time.sleep(2)
            try:
                status_span = card.find_element(By.CSS_SELECTOR, 'span.machine-status')
                status = status_span.text
                if '已关机' in status or 'stopped' in status:
                    print(f"✅ [{name} | {instance_id}] 状态已更新为「已关机」，关机成功！")
                    return True
                elif '运行中' in status or 'running' in status:
                    print(f"[{name}] 状态仍为「运行中」，继续等待... ({i+1}/{max_wait})")
                else:
                    print(f"[{name}] 当前状态: {status}，继续等待... ({i+1}/{max_wait})")
            except Exception:
                print(f"[{name}] 无法获取状态，继续等待... ({i+1}/{max_wait})")
        print(f"⚠️ [{name} | {instance_id}] 等待超时，未能确认关机状态")
        return False
    except Exception as e:
        print(f"❌ [{name} | {instance_id}] 关机失败: {e}")
        return False


def countdown_and_schedule(browser, inst, delay_seconds, task_queue):
    """倒计时线程：等待指定秒数后将实例加入关机队列"""
    name = inst["name"]
    instance_id = inst["id"]
    print(f"⏳ [{name} | {instance_id}] 倒计时 {delay_seconds} 秒开始...")
    time.sleep(delay_seconds)
    print(f"🔔 [{name} | {instance_id}] 时间到，加入关机队列")
    task_queue.put(inst)


def main():
    """主函数"""
    # 默认访问地址
    url = "https://gecp.ai.paratera.com/portal/x8B4vL6yZ3"
    
    print("=" * 60)
    print("     自动关机管理器 - Auto Shutdown Manager")
    print("=" * 60)
    
    browser = open_browser(url)

    print("\n📌 请在浏览器中完成登录操作...")
    print("登录完成后，回到终端按 Enter 键继续")
    input()

    cards = check_target_elements(browser)
    if not cards:
        print("❌ 未找到实例卡片，可能未登录成功或页面结构已变更")
        input("按 Enter 关闭浏览器...")
        browser.quit()
        return

    print(f"\n✅ 登录成功！找到 {len(cards)} 个实例")
    print("-" * 50)
    
    instances = []
    for idx, card in enumerate(cards, 1):
        info = get_instance_info(card)
        instances.append(info)
        print(f"{idx}. {info['name']} | ID: {info['id']}")

    print("\n请输入需要自动关机的实例编号（多个用逗号分隔，如 1,3），不需要则直接回车：")
    selection = input().strip()
    if not selection:
        print("未选择任何实例，退出")
        input("按 Enter 关闭浏览器...")
        browser.quit()
        return

    selected_indices = [int(x.strip()) - 1 for x in selection.split(",") if x.strip().isdigit()]
    selected_instances = [instances[i] for i in selected_indices if 0 <= i < len(instances)]

    if not selected_instances:
        print("未找到有效的实例编号")
        input("按 Enter 关闭浏览器...")
        browser.quit()
        return

    # 收集所有实例的关机时间
    tasks = []
    print("\n📝 请为每个实例设置关机延迟时间（秒）：")
    for inst in selected_instances:
        while True:
            t = input(f"  [{inst['name']}] 设置多少秒后关机？").strip()
            if t.isdigit():
                tasks.append({"instance": inst, "delay": int(t)})
                break
            else:
                print("    ❌ 请输入有效的数字（秒）")

    print(f"\n📋 已设置 {len(tasks)} 个实例的自动关机任务")
    print("🚀 所有倒计时同时开始...")
    print("-" * 50)

    # 创建任务队列和锁
    task_queue = queue.Queue()
    shutdown_lock = threading.Lock()

    # 启动所有倒计时线程（同时开始计时）
    for task in tasks:
        inst = task["instance"]
        delay = task["delay"]
        t = threading.Thread(target=countdown_and_schedule, args=(browser, inst, delay, task_queue))
        t.daemon = True
        t.start()

    # 主线程：串行执行关机操作
    completed = 0
    total = len(tasks)
    while completed < total:
        inst = task_queue.get()
        name = inst["name"]
        instance_id = inst["id"]
        print(f"\n🚀 开始执行 [{name} | {instance_id}] 的关机操作...")
        with shutdown_lock:
            shutdown_instance_sync(browser, inst["element"], name, instance_id)
        completed += 1
        print(f"📊 进度: {completed}/{total} 个实例已处理")

    print("\n" + "=" * 60)
    print("✅ 所有实例关机任务已完成！")
    print("=" * 60)
    print("按 Enter 键关闭浏览器并退出...")
    input()
    browser.quit()


if __name__ == "__main__":
    main()