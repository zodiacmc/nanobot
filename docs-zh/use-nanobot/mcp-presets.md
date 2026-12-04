# MCP 服务预设

打开 **应用 → 工具 → MCP**，找到所需服务，填写连接信息后选择 **Connect**。预设保存 MCP 服务器配置，由网关发现和执行工具。每个服务仍需要自己的账号访问权限和授权。下表列出全部内置预设。

远程 HTTP/SSE 服务需要代理时，先在 **Settings → Advanced → Shared proxy** 设置共享地址，再在连接窗口打开 **Use proxy**，然后选择 **Connect**。网关的 MCP 请求和授权会使用这条网络路径。浏览器登录页仍使用浏览器自己的网络设置。本地 stdio 服务器使用各自的网络配置。

## 托管服务

浏览器登录使用服务自身的 MCP OAuth 流程。API 密钥预设会要求下表列出的凭据，并将其加入所需的 HTTP 请求头或 URL 参数。在凭据字段中粘贴令牌本身即可。

| 服务 | 认证方式 | 设置说明 |
| --- | --- | --- |
| Browserbase | API 密钥 | [官方指南](https://docs.browserbase.com/integrations/mcp/setup) |
| Firecrawl | 无需认证（免密钥预设） | [官方指南](https://docs.firecrawl.dev/use-cases/developers-mcp) |
| Parallel Search | 无需认证（匿名访问） | [官方指南](https://docs.parallel.ai/integrations/mcp/search-mcp) |
| Exa | 无需认证 | [官方指南](https://exa.ai/mcp) |
| Microsoft Learn | 无需认证（公开文档） | [官方指南](https://learn.microsoft.com/en-us/training/support/mcp) |
| Xmind | 浏览器 OAuth | [官方指南](https://xmind.com/user-guide/xmind-mcp) |
| Notion | 浏览器 OAuth | [官方指南](https://developers.notion.com/guides/mcp/get-started-with-mcp) |
| Linear | 浏览器 OAuth | [官方指南](https://linear.app/docs/mcp) |
| Stripe | 浏览器 OAuth | [官方指南](https://docs.stripe.com/mcp) |
| monday.com | 浏览器 OAuth | [官方指南](https://developer.monday.com/api-reference/docs/mcp-dynamic-client-registration) |
| ClickUp | 浏览器 OAuth | [官方指南](https://developer.clickup.com/docs/connect-an-ai-assistant-to-clickups-mcp-server) |
| Todoist | 浏览器 OAuth | [官方指南](https://developer.todoist.com/api/v1/) |
| Airtable | 浏览器 OAuth | [官方指南](https://support.airtable.com/articles/9897799762-using-the-airtable-mcp-server) |
| Miro | 浏览器 OAuth | [官方指南](https://developers.miro.com/docs/connecting-to-miro-mcp) |
| Whimsical | 浏览器 OAuth | [官方指南](https://whimsical.com/learn/integrations/mcp) |
| Supabase (remote) | 浏览器 OAuth | [官方指南](https://supabase.com/docs/guides/ai-tools/mcp) |
| Neon | 浏览器 OAuth | [官方指南](https://neon.com/docs/ai/neon-mcp-server) |
| Vercel | 浏览器 OAuth | [官方指南](https://vercel.com/docs/agent-resources/vercel-mcp) |
| Render | API 密钥或令牌 | [官方指南](https://render.com/docs/mcp-server) |
| Railway | 浏览器 OAuth | [官方指南](https://docs.railway.com/ai/mcp-server) |
| WordPress.com | 浏览器 OAuth | [官方指南](https://developer.wordpress.com/docs/mcp/connect-custom-mcp-client/) |
| Webflow | 浏览器 OAuth | [官方指南](https://developers.webflow.com/mcp/reference/getting-started) |
| Wix | 浏览器 OAuth | [官方指南](https://dev.wix.com/docs/overview/ai-the-wix-platform/the-wix-mcp) |
| Granola | 浏览器 OAuth | [官方指南](https://help.granola.ai/article/granola-mcp) |
| Fireflies | 浏览器 OAuth | [官方指南](https://guide.fireflies.ai/articles/8272956938-learn-about-the-fireflies-mcp-server-model-context-protocol) |
| Otter.ai | 浏览器 OAuth | [官方指南](https://help.otter.ai/hc/en-us/articles/35287607569687-Otter-MCP-Server) |
| Plaud | 浏览器 OAuth | [官方指南](https://support.plaud.ai/hc/en-us/articles/57751078986265-Plaud-MCP) |
| Read AI | 浏览器 OAuth | [官方指南](https://support.read.ai/hc/en-us/articles/49381158409491-MCP-Server) |
| Superhuman Mail | 浏览器 OAuth | [官方指南](https://help.superhuman.com/hc/en-us/articles/46005696690317-Superhuman-Mail-MCP-Server) |
| Calendly | 浏览器 OAuth | [官方指南](https://developer.calendly.com/docs/mcp/calendly-mcp-server) |
| Attio | 浏览器 OAuth | [官方指南](https://attio.com/help/reference/how-to-guides/attio-mcp-prompts-and-best-practices) |
| Close | 浏览器 OAuth | [官方指南](https://developer.close.com/mcp) |
| Apollo.io | 浏览器 OAuth | [官方指南](https://docs.apollo.io/docs/apollo-mcp) |
| Ashby | 浏览器 OAuth | [官方指南](https://docs.ashbyhq.com/ashby-mcp-server-beta) |
| Gusto | 浏览器 OAuth | [官方指南](https://gusto.com/product/integrations/gusto_mcp) |
| Ramp | 浏览器 OAuth | [官方指南](https://support.ramp.com/ramp-mcp) |
| Mercury | 浏览器 OAuth | [官方指南](https://docs.mercury.com/docs/connecting-mercury-mcp) |
| Higgsfield | 浏览器 OAuth | [官方指南](https://higgsfield.ai/creator-hub/help-center/integrations/what-is-higgsfield-mcp) |
| OpenArt | 浏览器 OAuth | [官方指南](https://openart.ai/mcp/) |
| Runway | 浏览器 OAuth | [官方指南](https://help.runwayml.com/hc/en-us/articles/51931843164691-Connecting-to-Runway-MCP) |
| PostHog | 浏览器 OAuth | [官方指南](https://posthog.com/docs/model-context-protocol/codex) |
| Amplitude | 浏览器 OAuth | [官方指南](https://amplitude.com/docs/amplitude-ai/amplitude-mcp) |
| Statsig | 浏览器 OAuth | [官方指南](https://docs.statsig.com/integrations/mcp/manual-setup) |
| Hex | 浏览器 OAuth | [官方指南](https://learn.hex.tech/docs/api-integrations/mcp-server) |
| MotherDuck | 浏览器 OAuth | [官方指南](https://motherduck.com/docs/key-tasks/ai-and-motherduck/mcp-setup/) |
| Consensus | 浏览器 OAuth | [官方指南](https://docs.consensus.app/consensus-mcp) |
| Scite | 浏览器 OAuth | [官方指南](https://scite.ai/mcp) |
| Tavily | 浏览器 OAuth | [官方指南](https://docs.tavily.com/documentation/mcp) |
| Atlassian | 浏览器 OAuth | [官方指南](https://support.atlassian.com/atlassian-ai-gateway/docs/get-started-with-the-atlassian-remote-mcp-server/) |
| Trello | 浏览器 OAuth | [官方指南](https://support.atlassian.com/trello/docs/connect-trello-to-ai-assistants-with-trello-mcp/) |
| Readwise | 浏览器 OAuth | [官方指南](https://readwise.io/mcp) |
| GitHub (remote) | API 密钥或令牌 | [官方指南](https://github.com/github/github-mcp-server/blob/main/docs/remote-server.md) |
| Coda | API 密钥或令牌 | [官方指南](https://help.coda.io/hc/en-us/articles/44722661982989-Connect-to-the-Coda-MCP) |
| Deepnote | API 密钥或令牌 | [官方指南](https://deepnote.com/docs/deepnote-mcp) |
| Hunter | API 密钥或令牌 | [官方指南](https://hunter.io/api-documentation) |
| Ahrefs | API 密钥或令牌 | [官方指南](https://docs.ahrefs.com/en/mcp/docs/copilot-studio) |
| AgentMail | API 密钥或令牌 | [官方指南](https://docs.agentmail.to/integrations/mcp) |
| Similarweb | API 密钥或令牌 | [官方指南](https://developers.similarweb.com/docs/copilot-mcp-integration) |
| Instacart | API 密钥或令牌 | [官方指南](https://docs.instacart.com/developer_platform_api/guide/tutorials/mcp/) |
| Datadog | API 密钥或令牌；需填写服务的 MCP URL | [官方指南](https://docs.datadoghq.com/mcp_server/setup/) |
| DigitalOcean | API 密钥或令牌；需填写服务的 MCP URL | [官方指南](https://docs.digitalocean.com/reference/mcp/configure-mcp/) |
| Metabase | 浏览器 OAuth；需填写服务的 MCP URL | [官方指南](https://www.metabase.com/docs/latest/ai/mcp) |
| Sigma | 浏览器 OAuth；需填写服务的 MCP URL | [官方指南](https://help.sigmacomputing.com/docs/use-sigma-mcp-server) |
| Descript | 浏览器 OAuth；需填写服务的 MCP URL | [官方指南](https://help.descript.com/api-and-mcp/mcp) |
| Hugging Face | Hugging Face 令牌，可选 | [官方指南](https://huggingface.co/docs/hub/agents-mcp) |
| Wolfram | 无需认证 | [官方指南](https://support.wolfram.com/75237) |
| OpenAI Developers | 无需认证 | [官方指南](https://developers.openai.com/learn/docs-mcp) |
| Redis Docs | 无需认证 | [官方指南](https://redis.io/docs/latest/develop/setup/build-with-an-agent/) |
| Klaviyo | 浏览器 OAuth | [官方指南](https://developers.klaviyo.com/en/docs/connect_to_the_klaviyo_mcp_server) |
| Windsor.ai | 浏览器 OAuth | [官方指南](https://windsor.ai/mcp/) |
| Gong | 浏览器 OAuth | [官方指南](https://help.gong.io/docs/create-an-integration-to-connect-to-the-mcp-server) |
| MagicPath | 浏览器 OAuth | [官方指南](https://github.com/MagicPathAI/magicpath-agent-plugin) |
| WisdomAI | 浏览器 OAuth | [官方指南](https://docs.wisdom.ai/integrations/mcp-server/MCP-Server) |
| Mixpanel | 浏览器 OAuth | [官方指南](https://docs.mixpanel.com/docs/mcp) |
| HeyGen | 浏览器 OAuth | [官方指南](https://www.heygen.com/model-context-protocol) |
| TinyFish | 浏览器 OAuth | [官方指南](https://docs.tinyfish.ai/mcp-integration/index) |
| Vanta | 浏览器 OAuth | [官方指南](https://developer.vanta.com/docs/vanta-mcp) |
| Omni | 浏览器 OAuth | [官方指南](https://docs.omni.co/ai/mcp/authentication) |
| Metricool | 浏览器 OAuth | [官方指南](https://help.metricool.com/how-to-connect-metricools-mcp-eqp9h) |
| Supermetrics | 浏览器 OAuth | [官方指南](https://docs.supermetrics.com/docs/supermetrics-mcp-server) |
| Resend | 浏览器 OAuth | [官方指南](https://github.com/resend/resend-mcp) |
| Smartsheet | API 令牌 | [官方指南](https://developers.smartsheet.com/ai-mcp/smartsheet/install-the-smartsheet-mcp-server) |
| Lusha | API 密钥 | [官方指南](https://docs.lusha.com/mcp/overview) |
| Semrush | API 密钥 | [官方指南](https://developer.semrush.com/api/v3/introduction/semrush-mcp/) |
| Blockscout | PRO API 密钥 | [官方指南](https://github.com/blockscout/mcp-server) |
| Snowflake | 程序访问令牌；需填写服务的 MCP URL | [官方指南](https://www.snowflake.com/en/developers/guides/getting-started-with-snowflake-mcp-server/) |
| Parallel Task | API 密钥 | [官方指南](https://docs.parallel.ai/integrations/mcp/task-mcp) |
| Zoho CRM | 浏览器 OAuth；需填写服务的 MCP URL | [官方指南](https://www.zoho.com/crm/developer/docs/mcp/setup/claude.html) |
| Wispr Flow | 浏览器 OAuth | [官方指南](https://github.com/Wispr-AI/wispr-flow-plugin) |
| GitBook | 浏览器 OAuth | [官方指南](https://gitbook.com/docs/documentation/docs-as-code/gitbook-mcp) |
| Floot | 浏览器 OAuth | [官方指南](https://floot.com/docs/integrations/other-mcp-clients) |
| Clay | 浏览器 OAuth | [官方指南](https://university.clay.com/docs/connect-to-clay-mcp) |
| WPWriter | 浏览器 OAuth | [官方指南](https://www.wpwriter.com/html/abg_wp12.html) |
| WPVibe | 浏览器 OAuth | [官方指南](https://wpvibe.ai/connect/) |
| vidIQ | 浏览器 OAuth | [官方指南](https://support.vidiq.com/en/articles/15082430-vidiq-mcp) |
| Caliber | 浏览器 OAuth | [官方指南](https://caliberstrong.freshdesk.com/support/solutions/articles/48001282391-mcp-server-instructions) |
| COROS | 浏览器 OAuth | [官方指南](https://github.com/coroslab/COROS-MCP) |
| Namecheap | 浏览器 OAuth | [官方指南](https://www.namecheap.com/support/knowledgebase/article.aspx/10824/34/namecheap-mcp/) |
| GoDaddy | 无需认证 | [官方指南](https://developer.godaddy.com/en/docs/api-users/mcp) |
| ThoughtSpot Developer | 无需认证 | [官方指南](https://developers.thoughtspot.com/docs/SpotterCode) |
| Hostinger Mail | API 密钥或令牌 | [官方指南](https://api.mail.hostinger.com/) |
| GSC Wizard | API 密钥或令牌 | [官方指南](https://mcp.gscwizard.com/docs) |
| Pocket AI | API 密钥或令牌 | [官方指南](https://docs.heypocketai.com/docs/mcp) |
| Legal Data Hunter | 浏览器 OAuth | [官方指南](https://legaldatahunter.com/llms.txt) |
| RingCentral Phone | 浏览器 OAuth | [官方指南](https://developers.ringcentral.com/mcp/servers/ringex-phone-setup/) |
| Ubersuggest | 浏览器 OAuth | [官方指南](https://ubersuggest-mcp.neilpatelapi.com/docs) |
| Talarion Acumen | API 密钥或令牌 | [官方指南](https://docs.talarion.com/installation) |
| Databricks Genie | API 密钥或令牌；需填写服务的 MCP URL | [官方指南](https://docs.databricks.com/aws/en/agents/mcp-tools/authentication-networking) |
| TickTick | 浏览器 OAuth | [服务器元数据](https://mcp.ticktick.com/.well-known/oauth-protected-resource) |

Datadog 使用你所在站点的 MCP 端点，以及 Personal 或 Service Access Token。DigitalOcean 为不同服务提供各自的端点，复制所需服务的地址即可。Metabase 实例必须启用 MCP。Sigma 的 URL 从 **Profile → Integrations** 复制，Descript 的 URL 从 **Settings → Descript MCP** 复制。

Figma 使用桌面应用的本地 MCP 端点。Supabase 启动只读的本地服务器；**Supabase (remote)** 使用浏览器登录。GitHub 使用 Docker；**GitHub (remote)** 使用个人访问令牌。更改凭据会保留连接的工具选择、超时和其他已保存设置。

## 本地服务器

本地服务器运行在网关所在电脑上。请先安装各服务要求的运行环境或应用。Stdio 服务器使用 nanobot 数据目录下的受管工作目录，将运行时文件留在源码工作目录之外。Figma 通过 HTTP 连接本地桌面应用。

| 服务 | 必要条件 | 设置说明 |
| --- | --- | --- |
| Playwright | Node.js 和 npx | [服务器指南](https://playwright.dev/docs/getting-started-mcp) |
| Context7 | Node.js 和 npx；API 密钥可选 | [服务器指南](https://context7.com/docs/resources/all-clients) |
| AWS Documentation | uvx | [服务器指南](https://awslabs.github.io/mcp/servers/aws-documentation-mcp-server/) |
| Brave Search | Node.js、npx 和 Brave Search API 密钥 | [服务器指南](https://www.npmjs.com/package/@brave/brave-search-mcp-server) |
| Postman | Node.js、npx 和 Postman API 密钥 | [服务器指南](https://learning.postman.com/docs/developer/postman-api/postman-mcp-server/postman-mcp-local-server) |
| Figma | 已启用 MCP 的 Figma 桌面应用 | [服务器指南](https://help.figma.com/hc/en-us/articles/32132100833559-Guide-to-the-Figma-MCP-server) |
| GitHub | Docker 和 GitHub 令牌 | [服务器指南](https://github.com/github/github-mcp-server) |
| Supabase | Node.js、npx 和 Supabase 访问令牌 | [服务器指南](https://supabase.com/docs/guides/ai-tools/mcp) |
| Firebase | Node.js、npx，以及 Firebase CLI 登录 | [服务器指南](https://firebase.google.com/docs/ai-assistance/mcp-server) |
| MongoDB | Node.js、npx 和 MongoDB 连接字符串 | [服务器指南](https://www.mongodb.com/docs/mcp-server/local-mcp/security-best-practices/) |
| ClickHouse | uvx 和 ClickHouse 连接凭据 | [服务器指南](https://github.com/ClickHouse/mcp-clickhouse) |
| Redis | uvx 和 Redis 连接 URL | [服务器指南](https://github.com/redis/mcp-redis) |
| dbt | uvx，以及具有静态子域名的 dbt 账号 | [服务器指南](https://docs.getdbt.com/docs/dbt-ai/setup-local-mcp) |
| Google Workspace | uvx，以及启用了所需 API 的 Google Cloud OAuth 应用 | [服务器指南](https://github.com/taylorwilsdon/google_workspace_mcp) |
| Microsoft 365 | Node.js、npx，以及 Microsoft 工作或学校账号 | [服务器指南](https://github.com/Softeria/ms-365-mcp-server) |
| Adobe Express Developer | Node.js 和 npx | [服务器指南](https://developer.adobe.com/express/add-ons/docs/guides/getting-started/local-development/mcp-server) |
| Azure | Node.js、npx、Azure CLI，以及 Azure 登录 | [服务器指南](https://github.com/microsoft/mcp/tree/main/servers/Azure.Mcp.Server) |
| Tableau | Node.js 22.7.5 或更新版本、npx，以及 Tableau 个人访问令牌 | [服务器指南](https://github.com/tableau/tableau-mcp) |
| BigQuery | Node.js、npx、Google Application Default Credentials，以及 BigQuery 访问权限 | [服务器指南](https://docs.cloud.google.com/bigquery/docs/pre-built-tools-with-mcp-toolbox) |
| Salesforce DX | Node.js、npx、Salesforce CLI，以及已授权的默认目标组织 | [服务器指南](https://developer.salesforce.com/docs/platform/sfdx-dev/guide/sfdx-dev-mcp-server.html) |
| Shopify Developer | Node.js 18 或更新版本，以及 npx | [服务器指南](https://shopify.dev/docs/apps/build/ai-toolkit) |
| AWS | uvx、AWS CLI、已配置的 IAM 凭据，以及 AWS MCP 权限 | [服务器指南](https://docs.aws.amazon.com/agent-toolkit/latest/userguide/getting-started-aws-mcp-server.html) |
| Alation | uvx，以及 Alation 服务账号集成 | [服务器指南](https://github.com/Alation/alation-ai-agent-sdk/tree/main/python/dist-mcp) |
| Expedia Travel Recommendations | uvx 和 Expedia Travel Recommendations API 密钥 | [服务器指南](https://github.com/ExpediaGroup/expedia-travel-recommendations-mcp) |

Google Workspace 使用 Taylor Wilsdon 的社区服务器 `workspace-mcp`。创建 Google Cloud OAuth 应用，启用所需 API，再按服务器说明登录。它提供 Gmail、Drive、Calendar、Docs、Sheets、Slides、Contacts 等 Workspace 工具。Microsoft 365 使用 Softeria 面向工作或学校账号的社区服务器；请求其登录工具启动设备代码流程。租户管理员可能需要批准访问。个人 Outlook 账号可用不带 `--org-mode` 的自定义配置。

Firebase 使用 Firebase CLI 的登录状态。dbt 服务器自行完成浏览器登录，且要求账号有静态子域名。MongoDB 以 `--readOnly` 启动；ClickHouse 默认使用 HTTPS 和只读查询。Redis 接收连接 URL，例如 `rediss://default:password@your-redis-host:6379/0`。使用 `rediss://` 开启 TLS，端口应以你的部署为准。

Azure 使用 Azure CLI 登录状态。BigQuery 使用 Google Application Default Credentials 和你提供的项目 ID。Salesforce DX 使用已授权的默认目标组织，并启用 data、orgs 和 metadata 工具集。AWS 使用官方 SigV4 代理及你的 IAM 凭据；其预设连接 `us-east-1` 的托管端点。Alation 使用服务账号集成。Tableau 使用个人访问令牌，连接 Tableau Cloud 时还需要站点名称。

Gong 要求 Tech admin 创建 **Automatic** MCP 集成并注册 nanobot 的回调 URL。Vanta 要求 Admin 账号。Omni 要求管理员启用 AI、MCP 和个人访问令牌。Supermetrics 要求订阅包含 API 访问权限。Zoho CRM 为 Data Insights、Data Operations、Module Customization 和 Automation 提供不同的服务器 URL，请从设置指南中复制所需地址。

Semrush 预设使用 API 密钥，并添加 `Apikey` 授权前缀。Snowflake 要求托管 MCP 服务器 URL、程序访问令牌，以及该服务器所暴露工具的授权。对于预设采用美国端点的服务，可以查看提供方指南中的其他区域地址。

Clay 工作区管理员必须启用 MCP，并允许 **Unknown** 客户端动态注册。Databricks 的访问令牌预设支持本地测试使用的平台提供和已注册 MCP 服务；托管在 Databricks Apps 上的服务器需要注册客户端并使用 OAuth。Pocket、Hostinger Mail、GSC Wizard 和 Talarion 使用各自账号设置中签发的 API 密钥或令牌。

## 访问权限与能力限制

某项服务出现在其他产品的插件目录里，不代表它提供可通用的 MCP URL 或可复用凭据。原生 OAuth 预设要求服务支持授权服务器发现和动态客户端注册。要求固定 OAuth 客户端、客户端允许名单或额外接入审批的服务，需要单独配置，包括 [Asana](https://developers.asana.com/docs/integrating-with-asanas-mcp-server)、[HubSpot](https://developers.hubspot.com/docs/apps/developer-platform/build-apps/integrate-with-the-remote-hubspot-mcp-server)、[Slack](https://docs.slack.dev/ai/slack-mcp-server/)、[Canva](https://www.canva.dev/docs/apps/mcp/verify-app/) 和 [Dropbox](https://help.dropbox.com/integrations/connect-dropbox-mcp-server)。完成服务要求后，可使用兼容的本地服务器或自定义连接。

提供方的套餐、配额、已启用工具和组织政策仍然有效。配置已保存不等于运行时已经连接，应从 Apps 测试连接并查看实际工具列表。工具访问遵循提供方权限及 nanobot 的策略。[MCP 配置](configuration.md#mcp-model-context-protocol)介绍了工具允许名单、超时、OAuth 令牌存储和私有主机访问。

OpenAI Developers、Redis Docs 和 Adobe Express Developer 提供文档，不会授予私人 OpenAI 账号、Redis 数据库或 Adobe 设计的访问权限。Instacart 的 Developer Platform 服务器创建食谱页面和购物清单，不等同于基于账号的购物插件。能够使用 MCP 工具，也不表示支持其他宿主的嵌入式插件界面。

Shopify Developer 提供开发资料和验证功能，不提供经过认证的店铺管理连接。另一个 [Shop MCP](https://shopify.dev/changelog/posts/add-shopping-and-shop-pay-checkout-to-any-agent-with-shop-mcp) 目前要求 nanobot MCP SDK 尚不支持的协议版本。[tldraw 的 MCP App](https://tldraw.dev/blog/tldraw-mcp-app)依赖嵌入式交互画布，nanobot 不会渲染该画布。

[Box](https://developer.box.com/guides/box-mcp)、[G2](https://documentation.g2.com/docs/g2-mcp-server)、[Lovable](https://github.com/lovablelabs/mcp) 和 [Docusign](https://developers.docusign.com/platform/mcp-server/) 需要特定客户端的 OAuth 设置。[QuickBooks Online 本地服务器](https://github.com/intuit/quickbooks-online-mcp-server)要求 Intuit OAuth 应用、首次授权握手和本地构建。这些服务需要自定义连接，不能直接使用原生浏览器登录预设。

Expedia Travel Recommendations 基于 API 提供旅行建议，需要 Expedia API 密钥。GoDaddy 预设搜索公开域名数据。ThoughtSpot Developer 提供文档；其经过认证的管理端点需要自定义连接。[Zoom](https://developers.zoom.us/docs/mcp/servers/) 和 [Tredict](https://www.tredict.com/blog/mcp_server_docs/) 也需要各自的 OAuth 设置。

## 维护预设

内置目录维护在 [`nanobot/webui/mcp_presets.json`](https://github.com/HKUDS/nanobot/blob/0dc8679edcc6061fbcdf3de13c7e16000e9d1b65/nanobot/webui/mcp_presets.json)。每项声明服务器配置和设置字段。字段类型及默认值定义在 [`mcp_presets.py`](https://github.com/HKUDS/nanobot/blob/0dc8679edcc6061fbcdf3de13c7e16000e9d1b65/nanobot/webui/mcp_presets.py)，网关会在加载目录时验证。新增服务连接应写入 JSON 文件，并在此记录必要条件。
