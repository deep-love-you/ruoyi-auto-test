# 若依管理系统 自动化测试

[![CI](https://github.com/deep-love-you/ruoyi-auto-test/actions/workflows/tests.yml/badge.svg)](https://github.com/deep-love-you/ruoyi-auto-test/actions)

基于 **pytest + requests + Playwright** 的接口与 UI 自动化测试项目，被测系统为 [RuoYi-Vue 3.8.8](https://gitee.com/y_project/RuoYi-Vue)。

- GitHub：https://github.com/deep-love-you/ruoyi-auto-test
- Gitee：https://gitee.com/xi__he/ruoyi-auto-test

## 技术栈

| 层 | 技术 |
|---|---|
| 测试框架 | pytest |
| 接口请求 | requests |
| UI 驱动 | Playwright（Chromium） |
| 数据驱动 | YAML |
| 报告 | Allure |
| 环境 | Docker / Docker Compose |
| 持续集成 | GitHub Actions |

## 项目结构

```
api-test/
├── apis/                   # 接口封装（login：取验证码 → 登录 → 返回 token）
├── pages/                  # 页面对象（LoginPage）
├── cases/
│   ├── api/                # 接口用例（含并发同名新增用例）
│   └── ui/                 # UI 用例
├── config/settings.py       # 地址、账号、超时，支持环境变量覆盖
├── data/login.yaml          # 登录参数化数据
├── mock/mock_sms.py         # 本地 Mock 短信接口（端口 9000）
├── conftest.py              # fixture + 失败自动截图
├── Dockerfile.ci            # CI 构建后端镜像
├── docker-compose.ci.yml    # CI 启动 MySQL / Redis / 后端
├── requirements.txt
└── .github/workflows/tests.yml  # GitHub Actions
```

## 测试覆盖（共 11 条）

| 模块 | 用例数 | 说明 |
|---|---|---|
| 验证码接口 | 1 | 字段完整性、uuid 格式 |
| 登录接口 | 3 | 参数化：正常 / 密码错 / 用户名为空 |
| 用户管理接口 | 4 | 列表、详情、无 token 拦截 |
| 登录页 UI | 2 | 元素可见性、Cookie 免登录 |
| 并发新增同名用户 | 1 | 已知缺陷 BUG-005，标记 xfail(strict=True) |
| **合计** | **11** | |

## 设计要点

1. **分层**：`config` 配置、`apis` 接口、`pages` 页面对象、`cases` 用例、`data` 数据分开
2. **登录只做一次**：`admin_token` fixture（session 作用域）登录一次给全部用例用；验证码答案从 Redis 读取（仅测试环境）
3. **UI 免登录**：复用接口拿到的 token，注入 Cookie
4. **失败自动截图**：pytest 钩子在执行失败时截图到 `screenshots/`
5. **数据驱动**：`pytest.mark.parametrize` + YAML
6. **配置可切换**：`config/settings.py` 用 `os.environ.get`，环境变量 `WEB_URL`、`API_URL`、`REDIS_PASSWORD` 可覆盖默认值

## 持续集成（GitHub Actions）

每次 push 到 `main` 分支自动运行 `.github/workflows/tests.yml`：

1. 拉取若依 v3.8.8 源码（Gitee 官方仓库）
2. `mvn -B -DskipTests package` 打包后端 jar
3. `docker build -f Dockerfile.ci -t ruoyi-backend:v1 ./RuoYi-Vue` 构建镜像
4. `docker compose -f docker-compose.ci.yml up -d` 启动 MySQL、Redis、后端
5. 轮询确认后端已就绪，然后启动前端（Node 14.15.5，端口 8088）
6. 安装 pytest / Playwright 依赖，运行 `pytest cases/ -v`
7. 上传 Allure 原始结果，最后停止并删除容器

> 原来的 Gitee Go 构建机没有 Docker，所以真实环境的 CI 改到 GitHub Actions。

**CI 预期结果**：`10 passed, 1 xfailed`（xfail 的那条就是已知缺陷 BUG-005）。

## 本地运行

### 1. 启动被测环境

方式一：手动启动（原有方式）

```powershell
# 后端（8080）
cd RuoYi-Vue
& "$env:JAVA_HOME\bin\java.exe" -jar ruoyi-admin\target\ruoyi-admin.jar --spring.redis.password=pass4Redis

# 前端（80）
nvm use 14.15.5
cd RuoYi-Vue\ruoyi-ui
npm run dev
```

方式二：Docker Compose（本地文件在 `RuoYi-Vue\docker-compose.yml`）

```powershell
cd RuoYi-Vue
docker compose up -d      # MySQL:3307、Redis:6380、后端:18080
docker compose ps
```

> 本机端口映射避开已有服务：3307 / 6380 / 18080。本地 compose 时 `API_URL` 要设为 `http://localhost:18080`。

### 2. 安装测试依赖

```powershell
pip install -r requirements.txt
playwright install chromium
```

### 3. 运行测试

```powershell
pytest cases/ -v

# 只跑接口 / 只跑 UI
pytest cases/api/ -v
pytest cases/ui/ -v
```

### 4. 生成报告

```powershell
pytest cases/ --alluredir=reports/allure-results
allure serve reports/allure-results
```

## 已知缺陷

**BUG-005（禅道 #5）**：并发提交新增用户接口可创建同名用户（`sys_user.user_name` 唯一性校验失效）。

- 用例：`cases/api/test_user_concurrency.py::test_create_same_username_concurrently`
- 用 `pytest.mark.xfail(reason=..., strict=True)` 标记：当前是预期失败
- 如果哪天修复了，用例会 **XPASS**，strict=True 会让 CI 报错，提醒移除 xfail 标记

## 后续计划

- [x] CI 使用真实环境（Docker Compose 拉起若依）运行全量测试
- [ ] BUG-005 修复后回归并移除 xfail
- [ ] 增加更多业务模块用例（角色、部门、菜单）
- [ ] 增加性能测试脚本
