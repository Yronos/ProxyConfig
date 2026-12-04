我需要针对我的仓库进行一次整体改写，因为上游规则存在较大变动，同时为了提升此仓库规则处理的效率：
原始的仓库请你仔细分析 auto/ 文件夹下处理脚本等方式即可，之后的rules/ 文件夹多是这些脚步的产物
auto/Anywhere/ 是专门针对anywhere工具构建的，暂时不需要改动，其中的 auto/General/ 是我打算存放通用的重写后的规则处理脚本，就是提取这些处理中的共性功能，之后的auto/mihomo 是存放专门针对mihomo格式脚本，yaml格式mrs格式，auto/sing-box 是存放专门针对sing-box格式脚本，json和srs格式，这些处理逻辑，同样在我之前的脚本中有所体现。请将转换逻辑和过滤逻辑很好分离，并归类存放convert和filter文件夹，请合理规划分析。
其中存在一些特殊性质的的两个filter_cloudip和filter_rejectip脚本，使用的是其他作者编写的开源工具所以使用了Node.js环境，是否需要优化归类一下，使仓库更加整洁。
主要部分还是处理过滤和转换部分的逻辑，我希望源文件路径、存放路径、存放文件名称等这些自定义的内容可以单独提取出来，方便之后创建针对另一个应用时再次调用公共处理逻辑。
同时更改对应的workflows构建流程，原始的流程重复且臃肿，很容易导致并行执行多个工作流时出现错误，请帮助对应改写。
所有改写暂时不要直接在原始文件中改写，请新建改写，方便我对比查看，同时请写明注释。
我目前需要的逻辑除了已经存在在目前脚本中的一些逻辑，还希望添加
针对在文件中的"DOMAIN","DOMAIN-SUFFIX","DOMAIN-KEYWORD", "DOMAIN-WILDCARD", "IP-CIDR", "IP-CIDR6", "IP-ASN", "GEOIP", "USER-AGENT", "URL-REGEX", "PROCESS-NAME",等所有规则类型的一次性批量过滤剔除逻辑
我希望mihomo和sing-box的版本是动态变化的，需要随着最新的正式版本变动更新，保证时效性
针对自定义增删过滤转换等工作的入口，我希望能够分离开来，成为一个个独立的配置文件，这样就可以方便我后期添加新建针对新应用的过滤规则，而不会用直接更改原始的文件内容，实现最大程度解耦

我发现现在的结果还是距离预想存在一定差距：
针对auto目录下的各种py文件脚本，并没有完全实现提取共性，并将其抽象为调用的方法供调用，我发现General中的config中的recipes中还是大量调用了这些py脚本，我希望将这些py脚本的共性抽象成方法供使用，各种配置参数，请给出详细的解释说明并写在examples中。
我希望工作流尽可能的节省资源，如果针对某些规则发现只有执行日期变化，实际内容没有变化，则不进行改动即可。
说明文档还是不够完善，目录与指责需要完善列明，针对整个工作流程请按步骤详细说明，各种配置文件的配置参数请按表格列明写清除写全

现在请再次检查或者再次完善查看是否达到我目前需要的功能：
1.给出源文件，给出需要去除的完整文件（可多个本地或者远程文件），从中筛选，从源文件中去除后者文件的内容，要求将完全一致的内容进行去除，最后输出去除后的以源文件内容为主的内容
2.给出源文件，给出需要提取的完整文件，从中筛选，从源文件中找出能够被后者文件覆盖的内容，针对"DOMAIN-SUFFIX",这种类型为主，最后输出以源文件内容为主的内容
3.给出源文件，从中删除我给出的具体内容："DOMAIN,xxxxx","DOMAIN-SUFFIX,xxxxx","DOMAIN-KEYWORD,xxxxx", "DOMAIN-WILDCARD,xxxxx", "IP-CIDR,xxxxx", "IP-CIDR6,xxxxx", "IP-ASN,xxxxx", "GEOIP,xxxxx", "USER-AGENT,xxxxx", "URL-REGEX,xxxxx", "PROCESS-NAME,xxxxx",等所有可能的规则类型，完全一致时才删除
4.给出源文件，从中添加我给出的具体内容："DOMAIN,xxxxx","DOMAIN-SUFFIX,xxxxx","DOMAIN-KEYWORD,xxxxx", "DOMAIN-WILDCARD,xxxxx", "IP-CIDR,xxxxx", "IP-CIDR6,xxxxx", "IP-ASN,xxxxx", "GEOIP,xxxxx", "USER-AGENT,xxxxx", "URL-REGEX,xxxxx", "PROCESS-NAME,xxxxx",等所有可能的规则类型
5.给出源文件，从中仅保留被我给出的规则内容覆盖的内容：大部分我的需求是"DOMAIN-SUFFIX"这种类型，例如"DOMAIN-SUFFIX,com"仅保留后缀为com的域名规则这种要求，最后输出内容以源文件内容为主
6.给出源文件，从中删除被我给出的规则内容覆盖的内容："DOMAIN","DOMAIN-SUFFIX","DOMAIN-KEYWORD", "DOMAIN-WILDCARD", "IP-CIDR", "IP-CIDR6", "IP-ASN", "GEOIP", "USER-AGENT", "URL-REGEX", "PROCESS-NAME",等所有可能的规则类型，即从文件中删除这一类内容，因为大多数情况下，我会需要删除某些匹配效率低下的规则类型
7.我发现针对域名后缀的的功能是否可以根据我的第6条进行更改，因为原来根据后缀删除国家变体等后缀的做法，是不是就可以统一了，就不用单独写成："contains": [".cn"] 这种配置了吧？是不是写成"DOMAIN-SUFFIX,cn"，就可以解决问题
8.最后进行规则的检查，去除重复内容，暂时不需要进行大规模合并，因为domain规则的匹配效率好于domain-suffix一些，还有domain-keyword效率也是差一点，所以给出合并的需求选项，暂时默认不合并，在配置文件中可选
