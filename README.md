\# 电商平台UI自动化测试框架



\## 项目简介



基于 Python + Pytest + Selenium 构建的电商平台UI自动化测试框架，采用 POM 设计模式，覆盖电商核心业务流程。



\## 技术栈



| 技术 | 用途 |

|------|------|

| Python 3.12 | 编程语言 |

| Pytest | 测试框架 |

| Selenium | 浏览器自动化 |

| Allure | 测试报告 |

| YAML | 数据驱动 |

| Git | 版本控制 |



\## 框架结构

pytest-opencart/

├── pages/ # POM页面对象层

├── test\_cases/ # 测试用例层

├── data/ # 测试数据（YAML）

├── utils/ # 工具类

├── config/ # 配置文件

├── reports/ # 测试报告

├── conftest.py # Pytest配置

└── pytest.ini # Pytest配置





\## 测试覆盖



| 模块 | 用例数 | 状态 |

|------|--------|------|

| 登录 | 3 | ✅ |

| 搜索 | 8 | ✅ |

| 购物车 | 4 | ✅ |

| 结算 | 2 | ✅ |

| 注册 | 4 | ✅ |

| \*\*总计\*\* | \*\*21\*\* | ✅ |



环境搭建



1\. 安装 OpenCart（被测系统）



本项目测试的是 \[OpenCart](https://www.opencart.com/) 电商系统。



推荐使用本地部署：



1\. 安装 phpstudy 或 XAMPP

2\. 下载 OpenCart 最新版：https://www.opencart.com/download

3\. 将 OpenCart 解压到 `www/opencart` 目录

4\. 访问 `http://localhost/opencart/install` 完成安装

5\. 安装后删除 `install` 文件夹



> 详细安装教程请参考 \[OpenCart 官方文档](https://docs.opencart.com/)



2\. 准备测试数据



在 OpenCart 后台创建测试商品（如 iPhone、MacBook），或使用默认商品。



3\. 配置测试账号



修改 `data/users.yaml`，填入你的测试账号：



valid\_user:

&#x20; email: "你的测试账号@example.com"

&#x20; password: "你的密码"







快速开始



1\. 克隆项目

git clone https://github.com/你的用户名/pytest-opencart-automation.git

cd pytest-opencart-automation



2\. 安装依赖

python -m venv venv

venv\\Scripts\\activate  # Windows

source venv/bin/activate  # Mac/Linux

pip install -r requirements.txt



3\. 运行测试

pytest test\_cases/ -v -s



4\. 生成 Allure 报告

pytest test\_cases/ --alluredir=allure-results

allure serve allure-results



致谢

本项目测试的网站是 OpenCart，一个优秀的开源电商系统。











