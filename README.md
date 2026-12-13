# 若依管理系统 自动化测试

> ✅ **CI**：已接入 Gitee Go，推送 main 分支自动校验用例

基于 **pytest + Playwright** 的接口与 UI 自动化测试项目，被测系统为 [RuoYi-Vue 3.8.8](https://gitee.com/y_project/RuoYi-Vue)（若依后台管理系统）。

## 技术栈

| 层 | 技术 |
|---|---|
| 测试框架 | pytest |
| 接口请求 | requests |
| UI 驱动 | Playwright（Chromium） |
| 数据驱动 | YAML |
| 报告 | Allure |
| 持续集成 | Gitee Go |

## 项目结构

```
api-test/
├── apis/            # 接口封装（接口层）
│   └── login.py     #   登录：取验证码 → 登录 → 返回 token
├── pages/           # 页面对象（Page Object）
│   └── login_page.py
├── cases/           # 测试用例
│   ├── api/         #   接口用例
│   └── ui/          #   UI 用例
├── config/          # 环境配置（前后端地址、账号、超时）
├── data/            # 测试数据（YAML）
├── conftest.py      # 全局 fixture + 失败自动截图
└── requirements.txt # 依赖清单
```

## 设计要点

**1. 分层**
- 配置层 `config/`：`WEB_URL`（前端）、`API_URL`（后端）分开，改环境只改一处
- 接口层 `apis/`：封装请求细节，用例里只写业务
- 页面层 `pages/`：元素集中管理，前端改版只改一处
- 用例层 `cases/`：只写「测什么、断言什么」

**2. 登录只做一次**
- `admin_token` fixture（session 作用域）：整个测试会话只登录一次，所有用例共用
- 验证码通过读取 Redis 中的答案绕开（仅测试环境）

**3. UI 免登录**
- 复用接口拿到的 token，注入 Cookie，跳过登录页

**4. 失败自动截图**
- `pytest_runtest_makereport` 钩子：用例失败时自动截图到 `screenshots/`

**5. 持续集成**
- 推送 main 分支自动触发 Gitee Go 流水线
- 执行：安装依赖 → 校验用例可被收集

## 快速开始

### 1. 准备环境

被测系统需先启动：

```powershell
# 后端（8080）
cd RuoYi-Vue
& "$env:JAVA_HOME\bin\java.exe" -jar ruoyi-admin\target\ruoyi-admin.jar --spring.redis.password=pass4Redis

# 前端（80）
nvm use 14.15.5
cd RuoYi-Vue\ruoyi-ui
npm run dev
```

### 2. 安装依赖

```powershell
pip install -r requirements.txt
playwright install chromium
```

### 3. 运行测试

```powershell
# 全部
pytest cases/ -v

# 只跑接口
pytest cases/api/ -v

# 只跑 UI
pytest cases/ui/ -v
```

### 4. 生成报告

```powershell
pytest cases/ --alluredir=reports/allure-results
allure serve reports/allure-results
```

## 测试覆盖

| 模块 | 用例数 | 说明 |
|---|---|---|
| 验证码接口 | 1 | 字段完整性、uuid 格式 |
| 登录接口 | 3 | 参数化：正常 / 密码错 / 用户名为空 |
| 用户管理接口 | 4 | 列表、详情、无 token 拦截 |
| 登录页 UI | 2 | 元素可见性、Cookie 免登录 |
| **合计** | **10** | |

## 配置说明

`config/settings.py`：

```python
WEB_URL = "http://localhost"          # 前端
API_URL = "http://localhost:8080"     # 后端
REDIS_PASSWORD = "pass4Redis"         # 取验证码答案用
ADMIN = ("admin", "admin123")
```

## 后续计划

- [ ] CI 增加真实环境（docker-compose 拉起若依）
- [ ] 增加更多业务模块用例（角色、部门、菜单）
- [ ] 增加性能测试脚本
