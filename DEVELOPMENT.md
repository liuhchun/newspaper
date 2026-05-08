# 开发说明

## 项目结构

- `server.py`: Flask 服务入口，包含 API 路由和 Swagger 配置。
- `data_models.py`: SQLite 数据库连接、初始化和 CRUD 操作。
- `ocr_models.py`: 机器码生成、OCR 请求、远端授权校验和文件下载逻辑。
- `Config.py`: 读取 `config.txt` 并导出运行配置。
- `config.txt`: 本地运行配置，包含服务端口、OCR 服务地址和凭据。
- `paper.db`: SQLite 数据库文件。
- `requirements.txt`: Python 依赖列表。
- `README.md`: 旧版项目说明，当前内容与实际报纸/OCR API 有出入。

## 常用命令

安装依赖：

```bash
pip install -r requirements.txt
```

启动服务：

```bash
python server.py
```

服务地址由 `config.txt` 控制。当前配置为：

```text
HOST=0.0.0.0
PORT=5001
```

本机访问通常是 `http://127.0.0.1:5001`，Swagger UI 为 `http://127.0.0.1:5001/swagger/`。

## 配置项

配置文件为 `config.txt`，由 `Config.py` 读取。主要字段：

- `HOST`: Flask 监听地址。
- `PORT`: Flask 监听端口。
- `DEBUG`: Flask 调试开关。
- `json_entry_path`: OCR JSON 文件下载保存目录。
- `OCR_HOST`: OCR/授权服务地址。
- `OCR_USERNAME`: OCR 账号。
- `OCR_TOKEN`: OCR token。
- `HANVON_HOST`: 汉王 OCR 服务地址。

注意：`config.txt` 包含敏感凭据，提交或分享前需要确认是否应脱敏。

## 测试方式

当前项目没有发现 `pytest` 配置或测试用例。修改后建议至少做以下手动验证：

1. 确认 `config.txt` 配置可用，且机器码授权服务可访问。
2. 运行 `python server.py` 启动服务。
3. 打开 `/swagger/` 检查接口文档是否正常加载。
4. 依次验证基础数据和版次数据的新增、查询、更新、删除接口。

如后续补充自动化测试，建议使用 Flask test client，并为测试使用临时 SQLite 数据库，避免污染 `paper.db`。

## 注意事项

- `server.py` 导入时会执行 `init_db()` 和机器码授权校验，启动依赖外部网络服务。
- `paper.db` 现有表结构可能与 `init_db()` 中的新字段不完全一致；例如旧库可能缺少 `paper_section_info.ocr_status`，修改数据库相关逻辑时需要考虑迁移。
- `ocr_models.py` 中存在远端 HTTP 请求、文件读写和全局请求参数，改动时要留意并发和异常处理。
- 接口响应格式约定为 `{"code": ..., "message": ..., "data": ...}`，错误通常使用 `code: -1`。
- API 文档大量写在 `server.py` 的 Flasgger docstring 中，调整接口字段时应同步更新文档。
