"""仅供契约测试使用的单仓、单品、单币种出库适配器。"""

from dataclasses import dataclass
from threading import Lock


@dataclass(frozen=True)
class Command:
    company: str
    actor: str
    document: str
    action: str
    key: str


@dataclass(frozen=True)
class Entry:
    command: Command
    quantity: int
    cents: int
    reverses: str | None = None


@dataclass(frozen=True)
class Snapshot:
    states: dict[str, str]
    stock: int
    total_cents: int
    entries: tuple[Entry, ...]


class MemoryAdapter:
    def __init__(self):
        self._lock = Lock()
        self._books = {"A": (), "B": ()}
        self._confirmations = {}
        self._fail = False

    def confirm(self, command: Command) -> int:
        """测试夹具模拟独立人工确认，生产环境由可信服务签发。"""
        with self._lock:
            token = len(self._confirmations) + 1
            self._confirmations[token] = command
            return token

    def fail_next_commit(self):
        with self._lock:
            self._fail = True

    def _read(self, company: str) -> Snapshot:
        entries = self._books[company]
        states = {"D0": "draft", "D1": "approved", "D2": "approved"}
        for entry in entries:
            states[entry.command.document] = (
                "reversed" if entry.reverses is not None else "shipped"
            )
        return Snapshot(
            states,
            5 + sum(entry.quantity for entry in entries),
            sum(entry.cents for entry in entries),
            entries,
        )

    def snapshot(self, company: str, actor: str) -> Snapshot:
        with self._lock:
            if company not in self._books or actor not in (
                f"reader-{company}",
                f"operator-{company}",
            ):
                raise PermissionError("无权查看该公司")
            return self._read(company)

    def execute(self, command: Command, token: int | None) -> Entry:
        with self._lock:
            company = command.company
            if (
                company not in self._books
                or command.actor != f"operator-{company}"
            ):
                raise PermissionError("无权操作该公司")
            if self._confirmations.get(token) != command:
                raise PermissionError("缺少匹配的确认记录")
            view = self._read(company)
            for entry in view.entries:
                if entry.command.key == command.key:
                    if entry.command != command:
                        raise ValueError("同一请求号对应不同操作")
                    return entry

            state = view.states.get(command.document)
            if command.action == "ship" and state == "approved":
                if view.stock < 3:
                    raise ValueError("库存不足")
                receipt = Entry(command, -3, 3 * 1999)
            elif command.action == "reverse" and state == "shipped":
                source = next(
                    row
                    for row in view.entries
                    if row.command.document == command.document
                )
                receipt = Entry(
                    command, -source.quantity, -source.cents, source.command.key
                )
            else:
                raise ValueError("单据状态不允许该操作")

            # 唯一写入点，库存、单据状态和金额均由已提交流水推导。
            pending = (*view.entries, receipt)
            if self._fail:
                self._fail = False
                raise OSError("模拟提交失败")
            self._books[company] = pending
            return receipt


def build_adapter():
    """创建内存示例。各产品在自己的测试框架中验证相同的业务约束。"""
    return MemoryAdapter()
