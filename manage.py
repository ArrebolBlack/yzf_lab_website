"""Local runner, operator provisioning, and offline SQLite maintenance."""

import argparse
import getpass
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from labsite import create_app, instance_directory


def main():
    parser = argparse.ArgumentParser(description="YZF Lab 本地网站管理")
    commands = parser.add_subparsers(dest="command", required=True)
    init = commands.add_parser("init", help="初始化数据库和首个操作员")
    initial_content = init.add_mutually_exclusive_group()
    initial_content.add_argument("--demo", action="store_true", help="载入明确标注的演示内容")
    initial_content.add_argument("--legacy", action="store_true", help="在空实例载入经核对的北大实验室旧站资料")
    run = commands.add_parser("run", help="在本机启动预览")
    run.add_argument("--port", type=int, default=8095)
    account = commands.add_parser("account", help="创建操作员或重设密码")
    account.add_argument("username")
    backup = commands.add_parser("backup", help="备份到新文件")
    backup.add_argument("destination", type=Path)
    restore = commands.add_parser("restore", help="将备份还原到一个新数据库路径")
    restore.add_argument("source", type=Path)
    restore.add_argument("destination", type=Path)
    args = parser.parse_args()
    directory = instance_directory()
    database = directory / "lab.sqlite3"
    if args.command in {"backup", "restore"}:
        from labsite import maintenance
        if args.command == "backup":
            maintenance.backup(database, args.destination)
            print(f"备份已写入 {args.destination.resolve()}")
        else:
            maintenance.restore(args.destination, args.source)
            print(f"已还原到 {args.destination.resolve()}")
        return
    if args.command == "run" and not database.is_file():
        parser.error("请先执行 python manage.py init --demo 初始化本地实例。")
    app = create_app()
    if args.command == "run":
        from waitress import serve
        print(f"YZF Lab  http://127.0.0.1:{args.port}/", flush=True)
        serve(app, host="127.0.0.1", port=args.port, threads=6, max_request_body_size=10 * 1024 * 1024)
        return
    with app.app_context():
        if args.command == "init":
            from labsite.bootstrap import first_operator, seed_demo, seed_legacy
            if args.demo:
                seed_demo()
            elif args.legacy:
                seed_legacy()
            credentials = first_operator(directory)
            print(f"数据库就绪 {database}")
            if credentials:
                print(f"本机操作员登录资料已保存到 {credentials}")
        elif args.command == "account":
            from labsite.auth import set_account
            password = getpass.getpass("New password (12+ characters): ")
            if password != getpass.getpass("Confirm password: "):
                parser.error("两次输入的密码不同。")
            set_account(args.username, password)
            if args.username == "operator":
                (directory / "preview-account.txt").unlink(missing_ok=True)
            print("操作员账号已保存。旧会话将失效。")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as error:
        raise SystemExit(str(error)) from error
