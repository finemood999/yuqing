from app import create_app
import traceback

print("开始创建应用程序...")
try:
    app = create_app()
    print("应用程序创建成功！")
except Exception as e:
    print(f"应用程序创建失败：{e}")
    traceback.print_exc()