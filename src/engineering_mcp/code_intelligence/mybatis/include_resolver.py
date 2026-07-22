"""Resolve MyBatis <include> SQL fragments conservatively."""

from __future__ import annotations

from copy import deepcopy

from lxml import etree


class MyBatisIncludeResolver:
    def resolve(self, root: etree._Element) -> tuple[etree._Element, list[str]]:
        resolved = deepcopy(root)
        warnings: list[str] = []
        fragments = {node.get("id"): node for node in resolved.findall("sql") if node.get("id")}
        for include in list(resolved.iter("include")):
            refid = include.get("refid")
            if not refid:
                warnings.append("Encountered <include> without refid.")
                continue
            local_refid = refid.split(".")[-1]
            fragment = fragments.get(refid)
            if fragment is None:
                fragment = fragments.get(local_refid)
            parent = include.getparent()
            if parent is None:
                continue
            index = parent.index(include)
            if fragment is None:
                warnings.append(f"Unresolved MyBatis include refid={refid}.")
                include.text = f" /* unresolved include {refid} */ "
                continue
            replacement = deepcopy(fragment)
            replacement.tag = "trim"
            parent.remove(include)
            parent.insert(index, replacement)
        return resolved, warnings
