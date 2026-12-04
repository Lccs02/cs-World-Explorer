export type ExhibitArt = 'shipping' | 'silicon' | 'commons' | 'cities';

export interface Exhibit {
  id: string;
  title: string;
  subtitle: string;
  category: string;
  place: string;
  countryCode: string;
  duration: number;
  art: ExhibitArt;
  intro: string;
  sections: {
    kind: '事实' | '理论' | '观点';
    title: string;
    text: string;
    sourceIds: string[];
  }[];
  timeline: { year: number; title: string; text: string; sourceIds: string[] }[];
  sources: { id: string; title: string; publisher: string; url: string }[];
  fieldwork: { title: string; task: string; question: string };
}

export const exhibits: Exhibit[] = [
  {
    id: 'the-container',
    title: '一只箱子的航程',
    subtitle: '从纽瓦克港的 58 个货箱，理解一套通用尺寸如何改变生意。',
    category: '商业与贸易',
    place: '美国 · 纽瓦克港',
    countryCode: 'USA',
    duration: 3,
    art: 'shipping',
    intro: '想象你在码头等一批零件。船已经靠岸，你还得等工人把一件件货搬出船舱，再装上卡车。如果能把整个车厢吊走，这门生意会怎样改变？',
    sections: [
      { kind: '事实', title: '货物换船，箱子原封不动', text: '1956 年，改装油轮 Ideal X 从纽瓦克驶向休斯敦，甲板上载着 58 个可卸下的货箱。吊机把箱体放到卡车上，省去了在码头逐件拆装的工序。', sourceIds: ['voyage'] },
      { kind: '理论', title: '通用尺寸给服务商带来了什么？', text: '把码头的投资想成一台专用吊机。如果吊具能适配许多家公司的箱子，它就有更多机会工作；船公司也能把海运和公路接驳连成一项服务。这解释了为什么规格、锁扣和装卸设备要一起看。', sourceIds: ['local-impact', 'iso'] },
      { kind: '观点', title: '从老码头的一侧看', text: '一个港口节省的时间，可能对应着另一个港口必须承担的改造费用。若要判断当地居民是否受益，我会追踪老码头的岗位去了哪里，以及谁负担了新堆场的土地成本。', sourceIds: [] },
    ],
    timeline: [
      { year: 1956, title: '从公路接上海路', text: 'Ideal X 完成纽瓦克至休斯敦的试航。', sourceIds: ['voyage'] },
      { year: 1961, title: '为不同承运人制定共同规格', text: '国际标准化组织设立货运集装箱技术委员会 ISO/TC 104。', sourceIds: ['iso'] },
    ],
    sources: [
      { id: 'voyage', title: 'The Voyage to Containerization', publisher: '里士满联邦储备银行 · 2012', url: 'https://www.richmondfed.org/-/media/richmondfedorg/publications/research/econ_focus/2012/q2-3/pdf/economic_history.pdf' },
      { id: 'local-impact', title: 'The Local Impact of Containerization', publisher: 'Brooks、Gendron-Carrier 与 Rua · FEDS · 2018', url: 'https://www.federalreserve.gov/econres/feds/files/2018045pap.pdf' },
      { id: 'iso', title: 'Boxing clever – How standardization built a global economy', publisher: '国际标准化组织', url: 'https://www.iso.org/news/ref2215.html' },
    ],
    fieldwork: { title: '跟着一只周转筐走', task: '在快递站或超市观察五分钟。选一只周转筐，记下它在哪两个环节之间移动，交接时有没有人重新分拣里面的货物。', question: '如果下一环节换一种尺寸，谁会多做哪一步？' },
  },
  {
    id: 'the-cost-of-a-chip',
    title: '一枚芯片的成本曲线',
    subtitle: '回到摩尔 1965 年的图，看看纵轴到底量了什么。',
    category: '科技与产业',
    place: '美国 · 硅谷',
    countryCode: 'USA',
    duration: 3,
    art: 'silicon',
    intro: '你负责订购一批集成电路。工程师告诉你，一块芯片能装下更多元件。你大概还会问两个问题：一块合格芯片要多少钱？摊到每个元件又是多少钱？',
    sections: [
      { kind: '事实', title: '先找成本最低的那一点', text: '摩尔在 1965 年讨论了不同复杂度电路的单位元件成本。他观察到，使这项成本最低的每片元件数，此前大致每年翻倍，并把趋势外推到 1975 年。原图的纵轴记录元件数量，读者无法据此直接求出某个程序的运行速度。', sourceIds: ['moore65'] },
      { kind: '理论', title: '为何存在一个最低点？', text: '按摩尔的解释，多集成一些元件可以分摊封装等成本；但芯片变复杂以后，制造缺陷也会影响合格率。把这两种效应放在一起，单位元件成本可能先降后升。工艺进步又会移动最低点。', sourceIds: ['moore65'] },
      { kind: '观点', title: '给每条增长曲线写个标签', text: '看到“增长一倍”的产品宣传，我会先在纸上补全计量对象、时间区间和实验条件。芯片能容纳的元件数、处理一张图片的耗时和完成任务所需的电量，分别回答三个问题。', sourceIds: [] },
    ],
    timeline: [
      { year: 1965, title: '对十年后的芯片作出预测', text: '摩尔在 Electronics 发表文章，讨论单位元件成本最低时的集成规模。', sourceIds: ['moore65'] },
      { year: 1975, title: '重新估计增长速度', text: '摩尔在 IEDM 重新分析面积、工艺和设计的贡献，预计到这一年代末，复杂度的翻倍周期可能接近两年。', sourceIds: ['moore75'] },
    ],
    sources: [
      { id: 'moore65', title: 'Cramming More Components onto Integrated Circuits', publisher: 'Gordon E. Moore · Electronics · 1965', url: 'https://web.stanford.edu/class/cs114/readings/moore.pdf' },
      { id: 'moore75', title: 'Progress in Digital Integrated Electronics', publisher: 'Gordon E. Moore · IEEE IEDM · 1975', url: 'https://www.eng.auburn.edu/~vagrawal/COURSE/E7770_Spr07/READ/Gordon_Moore_1975_Speech.pdf' },
    ],
    fieldwork: { title: '看懂一张电子产品标签', task: '找一件手边的电子产品和它的包装或说明书。抄下一个芯片规格和一个使用体验指标，写下各自的单位。', question: '要从前一个指标推断后一个指标，你还需要做什么测量？' },
  },
  {
    id: 'water-at-the-tail',
    title: '水能流到渠尾吗？',
    subtitle: '沿着尼泊尔的一条灌渠，看看共同维护的规则如何运作。',
    category: '哲学与社会',
    place: '尼泊尔 · 灌溉农区',
    countryCode: 'NPL',
    duration: 3,
    art: 'commons',
    intro: '上游可以先开闸，下游要等水流过来。两边都希望水渠畅通，却未必愿意同一天出力清淤。面对这样一条渠，你会怎样判断一套分水规则公平、可行？',
    sections: [
      { kind: '事实', title: '把测量点放在渠尾', text: '奥斯特罗姆在诺奖讲座中回顾了尼泊尔灌溉系统的比较研究。研究者分别考察设施状况、不同季节渠尾农户能得到的水量和农业生产率。在考虑环境差异后，样本中农户自治系统的三项表现总体较好；各系统仍有差异。', sourceIds: ['lecture'] },
      { kind: '理论', title: '一条规则怎样持续运转？', text: '在这些田野案例中，农户开会协商规则，指定监督者，并约定违反规则的后果。比较两条渠时，除了看产权，还可以问谁能修改规则、谁看得见违规，以及负责维护的人能否从维护中受益。', sourceIds: ['lecture', 'governing'] },
      { kind: '观点', title: '先问最晚得到水的人', text: '如果会议只安排在渠首，我会先去渠尾访谈。总供水量相同的两套制度，可能让最后一户承担完全不同的风险。这是一个选择评估指标时的价值判断。', sourceIds: [] },
    ],
    timeline: [
      { year: 1990, title: '把使用者写进制度分析', text: '奥斯特罗姆出版《公共事物的治理》，比较多地共同管理资源的制度。', sourceIds: ['governing'] },
      { year: 1998, title: '比较尼泊尔灌溉系统', text: 'Wai Fung Lam 的研究比较了基础设施、治理制度与灌溉绩效。', sourceIds: ['lecture'] },
      { year: 2009, title: '从案例追问适用条件', text: '奥斯特罗姆在诺奖讲座中回顾尼泊尔案例及扩充样本后的结果。', sourceIds: ['lecture'] },
    ],
    sources: [
      { id: 'governing', title: 'Governing the Commons', publisher: 'Elinor Ostrom · Cambridge University Press · 1990', url: 'https://doi.org/10.1017/CBO9780511807763' },
      { id: 'lecture', title: 'Beyond Markets and States: Polycentric Governance of Complex Economic Systems', publisher: 'Elinor Ostrom · 诺奖讲座 · 2009', url: 'https://www.nobelprize.org/uploads/2018/06/ostrom_lecture.pdf' },
    ],
    fieldwork: { title: '读一份共享空间的规则', task: '到自习室、共享厨房或球场，看一眼预约或占用规则。分别记下谁能预约、谁负责处理超时、后来的人如何得到位置。', question: '如果只能访问一个使用者，你最想听谁的经历？' },
  },
  {
    id: 'a-street-for-staying',
    title: '路口也可以是客厅',
    subtitle: '走进巴塞罗那的超级街区，追问一条街应该为谁留出空间。',
    category: '城市与生活',
    place: '西班牙 · 巴塞罗那',
    countryCode: 'ESP',
    duration: 3,
    art: 'cities',
    intro: '把穿行的车辆引到街区外围，原先的十字路口便可以摆下桌椅。走进去看看，谁会停下来？再往外走一条街，居民听到的声音有变化吗？',
    sections: [
      { kind: '事实', title: '同一项干预，在不同街区得到不同结果', text: '巴塞罗那公共卫生署评估了三处超级街区。圣安东尼改造区域观测到二氧化氮浓度下降 25%；奥尔塔的污染物水平原本较低，前后变化没有达到统计显著。两地的测量结果应分别阅读。', sourceIds: ['health'] },
      { kind: '理论', title: '从一条街扩大到周边街道', text: '改变通行路径，可能同时改变车流出现的位置和居民接触噪声的地点。要检验这一解释，可以同期测量改造街道与外围街道，记录天气与时段，再结合居民的感受查找差异。', sourceIds: ['health', 'protocol'] },
      { kind: '观点', title: '给停留的人也记一笔', text: '如果一张统计表只记录每分钟通过多少人，长椅上的十分钟聊天就会消失。我会再记录停留活动，也给从外围街道经过的人留一个回答位置。', sourceIds: [] },
    ],
    timeline: [
      { year: 2016, title: '波布雷诺改造', text: '波布雷诺超级街区开始调整内部街道的交通组织。', sourceIds: ['protocol'] },
      { year: 2018, title: '圣安东尼开始第一阶段', text: '第二处案例在圣安东尼展开，之后与波布雷诺、奥尔塔一起进入健康影响评估。', sourceIds: ['protocol'] },
      { year: 2021, title: '公共卫生署公布评估', text: '报告并列呈现环境测量、活动观察和居民访谈。', sourceIds: ['health'] },
    ],
    sources: [
      { id: 'protocol', title: 'Study Protocol for the Evaluation of the Health Effects of Superblocks in Barcelona', publisher: 'Salut Als Carrers 研究团队 · 2020', url: 'https://pmc.ncbi.nlm.nih.gov/articles/PMC7215938/' },
      { id: 'health', title: 'Salut als Carrers: Results Report', publisher: '巴塞罗那公共卫生署 · 2021', url: 'https://www.aspb.cat/wp-content/uploads/2021/10/English-ASPB_salut-carrers-resultsreport-Superblocks.pdf' },
    ],
    fieldwork: { title: '对照两个路口', task: '在校园里选一个有座位的路口和一个主要供人通过的路口。相同时长内分别数一数经过的人、停留的人，记下当时的时段与天气。', question: '哪些差异可能来自周边建筑和人流，而非座位本身？' },
  },
];

/** Use the visitor's calendar date so a topic stays stable throughout their local day. */
export function dailyExhibit(date: Date = new Date()): Exhibit {
  const calendarDay = Math.floor(Date.UTC(date.getFullYear(), date.getMonth(), date.getDate()) / 86_400_000);
  return exhibits[((calendarDay % exhibits.length) + exhibits.length) % exhibits.length]!;
}
