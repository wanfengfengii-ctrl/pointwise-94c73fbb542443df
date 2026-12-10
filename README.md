# 紫外试片剂量账

一班仅从旧柜迁往新柜一次。每台机器用自己的目录启动；线路携带业务消息。打开已有目录表示接续该机。记录进程使用 Python 标准库及其 SQLite 支持。仓库根目录是模块运行目录。

`Cabinet(paths)` 接收本次线路实际可达的同柜记录机地址，至少两个不同地址才可受理。调用者可以在两次请求间更换可达机器。`submit([曝光号,试片号,辐照度,秒数])` 返回 `OK`、`MOVED` 或 `UNAVAILABLE`。两个编号为非空字符串，后两项为非负整数。同号对应同一次曝光，重送使用原内容。`submit_many(rows)` 是同一线路的批量送件入口，样例用它装入班底。`with cabinet.snapshot() as point` 开启读点，`point.rows()` 按曝光号递增交出四列原记录，游标可停读，只消费一遍。剂量以微焦每平方厘米计。`handover(old,new)` 办理或重试同一班移交。尚未启用的新柜写入报 `UNAVAILABLE`。

六机线路由临时 Unix 域套接字提供，同一次调用只能接触传入的地址。记录机没有其他机器的数据目录句柄。试验台控制程序可退出并在没有先前内存的情况下重建这些连接。班首数据不经外部服务。

`python3 -m unittest -v tests.test_shift` 核对单柜读写、重组、静态换柜与整理。`python3 -m bench.demo handover` 检查换掉旧柜首台后的两张回执，`python3 -m bench.demo delta` 单独核对复制期间的两笔曝光。`python3 -m bench.demo half` 和 `python3 -m bench.demo reopen` 分别在接班页半写和整页同步处中断，重试使用原六个目录。演示打印从读点和实际页写停点取得的数据。`python3 -m bench.demo load` 同时核对额定账、并发、回执和内存。32 MiB 班底仅按原曝光号字节计量，试片字段和本机存储开销另计。`python3 -m bench.verify` 逐项运行并保留业务失败。运行清单的 verify 和 demo 均从仓库根目录执行。