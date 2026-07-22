"""Render a standalone Knowledge Graph UI."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from engineering_mcp.knowledge.schema import KNOWLEDGE_SCHEMA_VERSION, get_knowledge_schema


def write_graph_html(project_id: str, graph: dict[str, Any], output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(render_graph_html(project_id, graph), encoding="utf-8")
    return output_path


def render_graph_html(project_id: str, graph: dict[str, Any]) -> str:
    payload = {
        "project_id": project_id,
        "generated_at": datetime.now(UTC).isoformat(),
        "schema_version": KNOWLEDGE_SCHEMA_VERSION,
        "schema": get_knowledge_schema(),
        "graph": graph,
    }
    data_json = json.dumps(payload, ensure_ascii=False, sort_keys=True).replace("</", "<\\/")
    return f"""<!doctype html>
<html lang="vi">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Knowledge Graph - {project_id}</title>
  <style>
    :root {{
      color-scheme: light;
      --bg: #f7f8fa;
      --panel: #ffffff;
      --border: #d8dde6;
      --text: #151922;
      --muted: #667085;
      --blue: #2f6fed;
      --green: #16875d;
      --amber: #b7791f;
      --red: #c24141;
      --violet: #6d5bd0;
      --cyan: #0f7f91;
      --shadow: 0 8px 20px rgba(20, 27, 40, 0.08);
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      overflow: hidden;
      background: var(--bg);
      color: var(--text);
      font: 13px/1.4 ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      letter-spacing: 0;
    }}
    .shell {{
      display: grid;
      grid-template-columns: 300px 1fr 340px;
      grid-template-rows: 56px calc(100vh - 56px);
      min-height: 100vh;
    }}
    header {{
      grid-column: 1 / 4;
      display: flex;
      align-items: center;
      gap: 16px;
      padding: 0 18px;
      background: var(--panel);
      border-bottom: 1px solid var(--border);
      min-width: 0;
    }}
    h1 {{
      font-size: 15px;
      font-weight: 650;
      margin: 0;
      white-space: nowrap;
    }}
    .meta {{
      display: flex;
      gap: 12px;
      color: var(--muted);
      min-width: 0;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }}
    .toolbar {{
      margin-left: auto;
      display: flex;
      align-items: center;
      gap: 8px;
    }}
    button, input, select {{
      border: 1px solid var(--border);
      background: var(--panel);
      color: var(--text);
      border-radius: 6px;
      font: inherit;
      min-height: 32px;
    }}
    button {{
      width: 36px;
      display: inline-grid;
      place-items: center;
      cursor: pointer;
    }}
    button:hover {{ border-color: #9aa7b7; }}
    .sidebar, .details {{
      overflow: auto;
      background: var(--panel);
    }}
    .sidebar {{
      border-right: 1px solid var(--border);
      padding: 14px;
    }}
    .details {{
      border-left: 1px solid var(--border);
      padding: 14px;
    }}
    .workspace {{
      position: relative;
      min-width: 0;
      background: #fbfcfe;
    }}
    #graphSvg {{
      display: block;
      width: 100%;
      height: 100%;
      cursor: grab;
    }}
    #graphSvg.dragging {{ cursor: grabbing; }}
    .control-group {{
      margin-bottom: 14px;
    }}
    .control-group label {{
      display: block;
      font-size: 11px;
      font-weight: 700;
      text-transform: uppercase;
      color: var(--muted);
      margin-bottom: 6px;
    }}
    .control-group input, .control-group select {{
      width: 100%;
      padding: 6px 8px;
    }}
    .stats {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 8px;
      margin-bottom: 16px;
    }}
    .stat {{
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 8px;
      background: #fbfcfe;
      min-height: 58px;
    }}
    .stat strong {{
      display: block;
      font-size: 20px;
      line-height: 1.1;
    }}
    .stat span {{ color: var(--muted); }}
    .legend {{
      display: grid;
      gap: 6px;
    }}
    .legend-row {{
      display: flex;
      align-items: center;
      gap: 8px;
      min-width: 0;
    }}
    .swatch {{
      width: 12px;
      height: 12px;
      border-radius: 50%;
      flex: 0 0 auto;
      border: 1px solid rgba(0, 0, 0, 0.15);
    }}
    .legend-row span:last-child {{
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }}
    .empty {{
      color: var(--muted);
      border: 1px dashed var(--border);
      border-radius: 8px;
      padding: 14px;
      background: #fff;
    }}
    .node circle {{
      stroke: #ffffff;
      stroke-width: 2;
      filter: drop-shadow(0 2px 4px rgba(20, 27, 40, 0.25));
    }}
    .node text {{
      pointer-events: none;
      paint-order: stroke;
      stroke: #ffffff;
      stroke-width: 4px;
      stroke-linejoin: round;
      fill: var(--text);
      font-size: 11px;
    }}
    .link {{
      stroke: #98a2b3;
      stroke-width: 1.6;
      marker-end: url(#arrow);
    }}
    .link.dimmed, .node.dimmed {{ opacity: 0.12; }}
    .link.selected {{ stroke: var(--red); stroke-width: 3; }}
    .node.selected circle {{ stroke: var(--red); stroke-width: 3; }}
    .edge-label {{
      font-size: 9px;
      fill: #475467;
      paint-order: stroke;
      stroke: #ffffff;
      stroke-width: 3px;
    }}
    .property-table {{
      width: 100%;
      border-collapse: collapse;
      margin-top: 8px;
      table-layout: fixed;
    }}
    .property-table th, .property-table td {{
      border-top: 1px solid var(--border);
      padding: 7px 0;
      vertical-align: top;
      word-break: break-word;
    }}
    .property-table th {{
      width: 116px;
      text-align: left;
      color: var(--muted);
      font-weight: 600;
    }}
    .pill-row {{
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      margin-top: 8px;
    }}
    .pill {{
      border: 1px solid var(--border);
      border-radius: 999px;
      padding: 2px 8px;
      color: #344054;
      background: #f9fafb;
      font-size: 12px;
    }}
    @media (max-width: 980px) {{
      .shell {{
        grid-template-columns: 240px 1fr;
        grid-template-rows: 56px calc(62vh - 56px) 38vh;
      }}
      header {{ grid-column: 1 / 3; }}
      .details {{
        grid-column: 1 / 3;
        border-left: 0;
        border-top: 1px solid var(--border);
      }}
    }}
  </style>
</head>
<body>
  <div class="shell">
    <header>
      <h1>Knowledge Graph</h1>
      <div class="meta">
        <span id="projectMeta"></span>
        <span id="schemaMeta"></span>
      </div>
      <div class="toolbar">
        <button id="fitButton" title="Fit graph">&#x2922;</button>
        <button id="resetButton" title="Reset filters">&#x21BA;</button>
      </div>
    </header>
    <aside class="sidebar">
      <div class="stats">
        <div class="stat"><strong id="nodeCount">0</strong><span>node</span></div>
        <div class="stat"><strong id="edgeCount">0</strong><span>quan hệ</span></div>
      </div>
      <div class="control-group">
        <label for="searchInput">Tìm Kiếm</label>
        <input id="searchInput" type="search" autocomplete="off" placeholder="id, tên, đường dẫn, table, endpoint">
      </div>
      <div class="control-group">
        <label for="groupFilter">Nhóm Node</label>
        <select id="groupFilter"></select>
      </div>
      <div class="control-group">
        <label for="labelFilter">Loại Node</label>
        <select id="labelFilter"></select>
      </div>
      <div class="control-group">
        <label for="edgeFilter">Quan Hệ</label>
        <select id="edgeFilter"></select>
      </div>
      <div class="control-group">
        <label>Chú Giải</label>
        <div id="legend" class="legend"></div>
      </div>
    </aside>
    <main class="workspace">
      <svg id="graphSvg" role="img" aria-label="Knowledge Graph visualization">
        <defs>
          <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M 0 0 L 10 5 L 0 10 z" fill="#98a2b3"></path>
          </marker>
        </defs>
        <g id="viewport">
          <g id="links"></g>
          <g id="edgeLabels"></g>
          <g id="nodes"></g>
        </g>
      </svg>
    </main>
    <aside class="details">
      <h2 id="detailTitle">Chi tiết</h2>
      <div id="detailBody" class="empty">Chọn một node hoặc quan hệ.</div>
    </aside>
  </div>
  <script id="graph-data" type="application/json">{data_json}</script>
  <script>
    const payload = JSON.parse(document.getElementById('graph-data').textContent);
    const graph = payload.graph || {{}};
    const nodes = (graph.nodes || []).map((node, index) => ({{
      ...node,
      index,
      x: 0,
      y: 0,
      vx: 0,
      vy: 0,
      visible: true
    }}));
    const nodeById = new Map(nodes.map(node => [node.id, node]));
    const edges = (graph.relationships || []).filter(edge => nodeById.has(edge.source_id) && nodeById.has(edge.target_id)).map((edge, index) => ({{
      ...edge,
      index,
      source: nodeById.get(edge.source_id),
      target: nodeById.get(edge.target_id),
      visible: true
    }}));
    const svg = document.getElementById('graphSvg');
    const viewport = document.getElementById('viewport');
    const linkLayer = document.getElementById('links');
    const labelLayer = document.getElementById('edgeLabels');
    const nodeLayer = document.getElementById('nodes');
    const searchInput = document.getElementById('searchInput');
    const groupFilter = document.getElementById('groupFilter');
    const labelFilter = document.getElementById('labelFilter');
    const edgeFilter = document.getElementById('edgeFilter');
    const schemaNodeTypes = ((payload.schema || {{}}).node_types || []);
    const schemaEdgeTypes = ((payload.schema || {{}}).edge_types || []);
    const edgeTextByType = new Map(schemaEdgeTypes.map(edge => [edge.relationship_type, edge.display_text || edge.description || humanizeRelationship(edge.relationship_type)]));
    const nodeDescriptionByLabel = new Map();
    schemaNodeTypes.forEach(definition => {{
      nodeDescriptionByLabel.set(definition.label, definition.description || definition.label);
      (definition.secondary_labels || []).forEach(label => {{
        if (!nodeDescriptionByLabel.has(label)) nodeDescriptionByLabel.set(label, definition.description || label);
      }});
    }});
    const nodeGroups = {{
      Project: 'Dự án',
      Repository: 'Dự án',
      Module: 'Dự án',
      SourceFile: 'File',
      BuildFile: 'File',
      ConfigurationFile: 'File',
      RequirementDocument: 'Requirement',
      JavaPackage: 'Java',
      JavaClass: 'Java',
      Class: 'Java',
      JavaInterface: 'Java',
      Interface: 'Java',
      JavaEnum: 'Java',
      Enum: 'Java',
      JavaMethod: 'Java',
      Method: 'Java',
      JavaConstructor: 'Java',
      JavaParameter: 'Java',
      JavaField: 'Java',
      Field: 'Java',
      MethodInvocation: 'Java',
      ObjectCreation: 'Java',
      Annotation: 'Java',
      Endpoint: 'API/Spring',
      SpringBean: 'API/Spring',
      SpringController: 'API/Spring',
      SpringService: 'API/Spring',
      SpringRepository: 'API/Spring',
      MyBatisMapper: 'MyBatis',
      MyBatisStatement: 'MyBatis',
      MyBatisSqlFragment: 'MyBatis',
      MyBatisResultMap: 'MyBatis',
      DynamicSqlFragment: 'MyBatis',
      SqlStatement: 'SQL/Database',
      SqlTableAlias: 'SQL/Database',
      SqlColumnReference: 'SQL/Database',
      Database: 'SQL/Database',
      DatabaseSchema: 'SQL/Database',
      Schema: 'SQL/Database',
      DatabaseTable: 'SQL/Database',
      Table: 'SQL/Database',
      DatabaseColumn: 'SQL/Database',
      Column: 'SQL/Database',
      DatabaseIndex: 'SQL/Database',
      DatabaseConstraint: 'SQL/Database',
      DatabaseView: 'SQL/Database',
      DatabaseProcedure: 'SQL/Database',
      DatabaseTrigger: 'SQL/Database',
      DatabaseSequence: 'SQL/Database',
      DatabaseSynonym: 'SQL/Database',
      Requirement: 'Requirement',
      BusinessFunction: 'Requirement',
      UseCase: 'Requirement',
      Screen: 'Requirement',
      BusinessRule: 'Requirement',
      AcceptanceCriterion: 'Requirement',
      TestSuite: 'Test',
      TestCase: 'Test',
      TestMethod: 'Test',
      GitCommit: 'Git/Task',
      GitChangedFile: 'Git/Task',
      GitBranch: 'Git/Task',
      GitTag: 'Git/Task',
      Task: 'Git/Task',
      TaskChangeSummary: 'Git/Task'
    }};
    const colors = {{
      Endpoint: '#2f6fed',
      SpringController: '#2f6fed',
      SpringService: '#155eef',
      SpringRepository: '#004e89',
      SpringBean: '#2970ff',
      JavaClass: '#6d5bd0',
      Class: '#6d5bd0',
      JavaInterface: '#7a4d1d',
      Interface: '#7a4d1d',
      JavaEnum: '#9e77ed',
      Enum: '#9e77ed',
      JavaMethod: '#16875d',
      Method: '#16875d',
      JavaConstructor: '#1a7f64',
      JavaParameter: '#4ca30d',
      JavaField: '#3f7f5f',
      Field: '#3f7f5f',
      MethodInvocation: '#039855',
      ObjectCreation: '#12b76a',
      Annotation: '#6941c6',
      MyBatisStatement: '#b7791f',
      MyBatisMapper: '#dc6803',
      MyBatisSqlFragment: '#f79009',
      MyBatisResultMap: '#b54708',
      DynamicSqlFragment: '#fdb022',
      SqlStatement: '#c24141',
      SqlTableAlias: '#d92d20',
      SqlColumnReference: '#f04438',
      Database: '#0e9384',
      DatabaseSchema: '#0f7f91',
      Schema: '#0f7f91',
      Table: '#0f7f91',
      DatabaseTable: '#0f7f91',
      DatabaseView: '#088ab2',
      Column: '#475467',
      DatabaseColumn: '#475467',
      DatabaseIndex: '#175cd3',
      DatabaseConstraint: '#3538cd',
      DatabaseProcedure: '#5925dc',
      DatabaseTrigger: '#7a2e0e',
      DatabaseSequence: '#667085',
      DatabaseSynonym: '#344054',
      RequirementDocument: '#a15c07',
      Requirement: '#a15c07',
      BusinessFunction: '#b93815',
      UseCase: '#c4320a',
      Screen: '#eaaa08',
      BusinessRule: '#b42318',
      AcceptanceCriterion: '#b54708',
      TestSuite: '#087443',
      TestCase: '#097969',
      TestMethod: '#039855',
      GitCommit: '#344054',
      GitChangedFile: '#475467',
      GitBranch: '#667085',
      GitTag: '#98a2b3',
      Task: '#7f56d9',
      TaskChangeSummary: '#9e77ed',
      SourceFile: '#667085'
    }};
    let transform = {{ x: 0, y: 0, k: 1 }};
    let selected = null;
    let running = true;
    const ZOOM_INTENSITY = 0.0012;
    const MIN_ZOOM = 0.22;
    const MAX_ZOOM = 3.2;

    document.getElementById('projectMeta').textContent = payload.project_id || 'unknown project';
    document.getElementById('schemaMeta').textContent = payload.schema_version || '';
    document.getElementById('nodeCount').textContent = nodes.length;
    document.getElementById('edgeCount').textContent = edges.length;

    function primaryLabel(node) {{
      const labels = node.labels || [];
      return labels.find(label => label !== 'Symbol') || labels[0] || 'Node';
    }}
    function displayName(node) {{
      const props = node.properties || {{}};
      return props.name || props.qualifiedName || props.path || props.requirementId || node.id;
    }}
    function nodeColor(node) {{
      return colors[primaryLabel(node)] || '#667085';
    }}
    function nodeGroup(node) {{
      for (const label of (node.labels || [])) {{
        if (nodeGroups[label]) return nodeGroups[label];
      }}
      return 'Khác';
    }}
    function textForNode(node) {{
      return [node.id, ...(node.labels || []), ...Object.values(node.properties || {{}})].join(' ').toLowerCase();
    }}
    function edgeDisplayText(type) {{
      return edgeTextByType.get(type) || humanizeRelationship(type);
    }}
    function humanizeRelationship(type) {{
      return String(type || '').toLowerCase().replaceAll('_', ' ');
    }}
    function initFilters() {{
      const schemaLabels = schemaNodeTypes.flatMap(definition => [definition.label, ...(definition.secondary_labels || [])]);
      const actualLabels = nodes.flatMap(node => node.labels || []);
      const labels = Array.from(new Set([...schemaLabels, ...actualLabels].filter(label => label && label !== 'Symbol'))).sort();
      const groups = Array.from(new Set([...Object.values(nodeGroups), ...nodes.map(node => nodeGroup(node))])).sort();
      groupFilter.innerHTML = '<option value="">Tất cả nhóm node</option>' + groups.map(group => `<option value="${{escapeHtml(group)}}">${{escapeHtml(group)}}</option>`).join('');
      labelFilter.innerHTML = '<option value="">Tất cả loại node</option>' + labels.map(label => `<option value="${{escapeHtml(label)}}">${{escapeHtml(label)}}</option>`).join('');
      const schemaEdgeNames = schemaEdgeTypes.map(edge => edge.relationship_type);
      const types = Array.from(new Set([...schemaEdgeNames, ...edges.map(edge => edge.relationship_type)])).sort((left, right) => edgeDisplayText(left).localeCompare(edgeDisplayText(right), 'vi'));
      edgeFilter.innerHTML = '<option value="">Tất cả quan hệ</option>' + types.map(type => `<option value="${{escapeHtml(type)}}">${{escapeHtml(edgeDisplayText(type))}}</option>`).join('');
      const legendLabels = Array.from(new Set(actualLabels.filter(label => label && label !== 'Symbol'))).sort().slice(0, 24);
      document.getElementById('legend').innerHTML = legendLabels.map(label => `<div class="legend-row"><span class="swatch" style="background:${{colors[label] || '#667085'}}"></span><span title="${{escapeHtml(nodeDescriptionByLabel.get(label) || label)}}">${{escapeHtml(label)}}</span></div>`).join('') || '<div class="empty">Chưa có node.</div>';
    }}
    function layoutInitial() {{
      const width = svg.clientWidth || 900;
      const height = svg.clientHeight || 640;
      const byLabel = new Map();
      nodes.forEach(node => {{
        const label = primaryLabel(node);
        if (!byLabel.has(label)) byLabel.set(label, []);
        byLabel.get(label).push(node);
      }});
      const groups = Array.from(byLabel.values());
      groups.forEach((group, groupIndex) => {{
        const angle = (groupIndex / Math.max(groups.length, 1)) * Math.PI * 2;
        const cx = width / 2 + Math.cos(angle) * Math.min(width, height) * 0.26;
        const cy = height / 2 + Math.sin(angle) * Math.min(width, height) * 0.26;
        group.forEach((node, index) => {{
          const localAngle = (index / Math.max(group.length, 1)) * Math.PI * 2;
          node.x = cx + Math.cos(localAngle) * (44 + group.length * 1.5);
          node.y = cy + Math.sin(localAngle) * (44 + group.length * 1.5);
        }});
      }});
    }}
    function render() {{
      linkLayer.innerHTML = edges.map(edge => `<line class="link" data-edge="${{edge.index}}"></line>`).join('');
      labelLayer.innerHTML = edges.map(edge => `<text class="edge-label" data-edge-label="${{edge.index}}">${{escapeHtml(edgeDisplayText(edge.relationship_type))}}</text>`).join('');
      nodeLayer.innerHTML = nodes.map(node => {{
        const label = primaryLabel(node);
        const name = displayName(node).split('.').pop();
        return `<g class="node" data-node="${{node.index}}"><circle r="12" fill="${{nodeColor(node)}}"></circle><text x="16" y="4">${{escapeHtml(shorten(name, 34))}}</text><title>${{escapeHtml(label)}}: ${{escapeHtml(displayName(node))}}</title></g>`;
      }}).join('');
      nodeLayer.querySelectorAll('.node').forEach(element => {{
        const node = nodes[Number(element.dataset.node)];
        element.addEventListener('click', event => {{
          event.stopPropagation();
          selected = {{ type: 'node', item: node }};
          showDetails();
          updateVisibility();
        }});
        attachNodeDrag(element, node);
      }});
      linkLayer.querySelectorAll('.link').forEach(element => {{
        const edge = edges[Number(element.dataset.edge)];
        element.addEventListener('click', event => {{
          event.stopPropagation();
          selected = {{ type: 'edge', item: edge }};
          showDetails();
          updateVisibility();
        }});
      }});
    }}
    function tick() {{
      if (running) {{
        simulate();
        updatePositions();
        requestAnimationFrame(tick);
      }}
    }}
    function simulate() {{
      const visibleNodes = nodes.filter(node => node.visible);
      const centerX = (svg.clientWidth || 900) / 2;
      const centerY = (svg.clientHeight || 640) / 2;
      visibleNodes.forEach(node => {{
        node.vx += (centerX - node.x) * 0.0008;
        node.vy += (centerY - node.y) * 0.0008;
      }});
      edges.filter(edge => edge.visible).forEach(edge => {{
        const dx = edge.target.x - edge.source.x;
        const dy = edge.target.y - edge.source.y;
        const distance = Math.max(Math.sqrt(dx * dx + dy * dy), 1);
        const force = (distance - 116) * 0.0018;
        const fx = dx / distance * force;
        const fy = dy / distance * force;
        edge.source.vx += fx;
        edge.source.vy += fy;
        edge.target.vx -= fx;
        edge.target.vy -= fy;
      }});
      for (let i = 0; i < visibleNodes.length; i += 1) {{
        for (let j = i + 1; j < visibleNodes.length; j += 1) {{
          const a = visibleNodes[i];
          const b = visibleNodes[j];
          const dx = b.x - a.x;
          const dy = b.y - a.y;
          const distance2 = Math.max(dx * dx + dy * dy, 36);
          const force = Math.min(180 / distance2, 0.16);
          a.vx -= dx * force;
          a.vy -= dy * force;
          b.vx += dx * force;
          b.vy += dy * force;
        }}
      }}
      visibleNodes.forEach(node => {{
        node.vx *= 0.86;
        node.vy *= 0.86;
        node.x += node.vx;
        node.y += node.vy;
      }});
    }}
    function updatePositions() {{
      linkLayer.querySelectorAll('.link').forEach(element => {{
        const edge = edges[Number(element.dataset.edge)];
        element.setAttribute('x1', edge.source.x);
        element.setAttribute('y1', edge.source.y);
        element.setAttribute('x2', edge.target.x);
        element.setAttribute('y2', edge.target.y);
      }});
      labelLayer.querySelectorAll('.edge-label').forEach(element => {{
        const edge = edges[Number(element.dataset.edgeLabel)];
        element.setAttribute('x', (edge.source.x + edge.target.x) / 2);
        element.setAttribute('y', (edge.source.y + edge.target.y) / 2);
      }});
      nodeLayer.querySelectorAll('.node').forEach(element => {{
        const node = nodes[Number(element.dataset.node)];
        element.setAttribute('transform', `translate(${{node.x}},${{node.y}})`);
      }});
    }}
    function updateVisibility() {{
      const q = searchInput.value.trim().toLowerCase();
      const selectedGroup = groupFilter.value;
      const selectedLabel = labelFilter.value;
      const selectedEdge = edgeFilter.value;
      nodes.forEach(node => {{
        const groupOk = !selectedGroup || nodeGroup(node) === selectedGroup;
        const labelOk = !selectedLabel || (node.labels || []).includes(selectedLabel);
        const searchOk = !q || textForNode(node).includes(q);
        node.visible = groupOk && labelOk && searchOk;
      }});
      edges.forEach(edge => {{
        const edgeOk = !selectedEdge || edge.relationship_type === selectedEdge;
        edge.visible = edgeOk && edge.source.visible && edge.target.visible;
      }});
      nodeLayer.querySelectorAll('.node').forEach(element => {{
        const node = nodes[Number(element.dataset.node)];
        element.style.display = node.visible ? '' : 'none';
        element.classList.toggle('selected', selected && selected.type === 'node' && selected.item === node);
        element.classList.toggle('dimmed', selected && selected.type === 'edge' && selected.item.source !== node && selected.item.target !== node);
      }});
      linkLayer.querySelectorAll('.link').forEach(element => {{
        const edge = edges[Number(element.dataset.edge)];
        element.style.display = edge.visible ? '' : 'none';
        element.classList.toggle('selected', selected && selected.type === 'edge' && selected.item === edge);
        element.classList.toggle('dimmed', selected && selected.type === 'node' && selected.item !== edge.source && selected.item !== edge.target);
      }});
      labelLayer.querySelectorAll('.edge-label').forEach(element => {{
        const edge = edges[Number(element.dataset.edgeLabel)];
        element.style.display = edge.visible ? '' : 'none';
      }});
      document.getElementById('nodeCount').textContent = nodes.filter(node => node.visible).length;
      document.getElementById('edgeCount').textContent = edges.filter(edge => edge.visible).length;
    }}
    function showDetails() {{
      const title = document.getElementById('detailTitle');
      const body = document.getElementById('detailBody');
      if (!selected) {{
        title.textContent = 'Chi tiết';
        body.className = 'empty';
        body.textContent = 'Chọn một node hoặc quan hệ.';
        return;
      }}
      body.className = '';
      if (selected.type === 'node') {{
        const node = selected.item;
        title.textContent = shorten(displayName(node), 44);
        body.innerHTML = `<div class="pill-row">${{(node.labels || []).map(label => `<span class="pill">${{escapeHtml(label)}}</span>`).join('')}}</div>${{tableHtml({{ id: node.id, ...node.properties, evidence: node.evidence }})}}`;
      }} else {{
        const edge = selected.item;
        const edgeProperties = {{ ...(edge.properties || {{}}) }};
        delete edgeProperties.confidence;
        delete edgeProperties.resolution;
        title.textContent = edgeDisplayText(edge.relationship_type);
        body.innerHTML = tableHtml({{
          quan_he: edgeDisplayText(edge.relationship_type),
          node_nguon: displayName(edge.source),
          node_dich: displayName(edge.target),
          id_nguon: edge.source_id,
          id_dich: edge.target_id,
          do_tin_cay: edge.confidence,
          trang_thai_phan_giai: edge.resolution,
          ...edgeProperties,
          evidence: edge.evidence
        }});
      }}
    }}
    function tableHtml(data) {{
      return `<table class="property-table"><tbody>${{Object.entries(data || {{}}).map(([key, value]) => `<tr><th>${{escapeHtml(key)}}</th><td>${{escapeHtml(formatValue(value))}}</td></tr>`).join('')}}</tbody></table>`;
    }}
    function formatValue(value) {{
      if (value === null || value === undefined) return '';
      if (typeof value === 'object') return JSON.stringify(value, null, 2);
      return String(value);
    }}
    function shorten(value, max) {{
      const text = String(value || '');
      return text.length > max ? text.slice(0, max - 3) + '...' : text;
    }}
    function escapeHtml(value) {{
      return String(value ?? '').replace(/[&<>"']/g, char => ({{ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }}[char]));
    }}
    function applyTransform() {{
      viewport.setAttribute('transform', `translate(${{transform.x}},${{transform.y}}) scale(${{transform.k}})`);
    }}
    function fitGraph() {{
      const visibleNodes = nodes.filter(node => node.visible);
      if (!visibleNodes.length) return;
      const minX = Math.min(...visibleNodes.map(node => node.x));
      const maxX = Math.max(...visibleNodes.map(node => node.x));
      const minY = Math.min(...visibleNodes.map(node => node.y));
      const maxY = Math.max(...visibleNodes.map(node => node.y));
      const width = svg.clientWidth || 900;
      const height = svg.clientHeight || 640;
      const graphWidth = Math.max(maxX - minX, 120);
      const graphHeight = Math.max(maxY - minY, 120);
      transform.k = Math.min(width / graphWidth, height / graphHeight, 1.8) * 0.82;
      transform.x = width / 2 - ((minX + maxX) / 2) * transform.k;
      transform.y = height / 2 - ((minY + maxY) / 2) * transform.k;
      applyTransform();
    }}
    function attachPanZoom() {{
      let pan = null;
      svg.addEventListener('wheel', event => {{
        event.preventDefault();
        const factor = Math.min(Math.max(Math.exp(-event.deltaY * ZOOM_INTENSITY), 0.92), 1.08);
        const rect = svg.getBoundingClientRect();
        const px = event.clientX - rect.left;
        const py = event.clientY - rect.top;
        transform.x = px - (px - transform.x) * factor;
        transform.y = py - (py - transform.y) * factor;
        transform.k = Math.min(Math.max(transform.k * factor, MIN_ZOOM), MAX_ZOOM);
        applyTransform();
      }}, {{ passive: false }});
      svg.addEventListener('mousedown', event => {{
        if (event.target.closest('.node')) return;
        pan = {{ x: event.clientX, y: event.clientY, tx: transform.x, ty: transform.y }};
        svg.classList.add('dragging');
      }});
      window.addEventListener('mousemove', event => {{
        if (!pan) return;
        transform.x = pan.tx + event.clientX - pan.x;
        transform.y = pan.ty + event.clientY - pan.y;
        applyTransform();
      }});
      window.addEventListener('mouseup', () => {{
        pan = null;
        svg.classList.remove('dragging');
      }});
      svg.addEventListener('click', event => {{
        if (event.target === svg) {{
          selected = null;
          showDetails();
          updateVisibility();
        }}
      }});
    }}
    function attachNodeDrag(element, node) {{
      let dragging = null;
      element.addEventListener('mousedown', event => {{
        event.stopPropagation();
        dragging = {{ x: event.clientX, y: event.clientY, nx: node.x, ny: node.y }};
      }});
      window.addEventListener('mousemove', event => {{
        if (!dragging) return;
        node.x = dragging.nx + (event.clientX - dragging.x) / transform.k;
        node.y = dragging.ny + (event.clientY - dragging.y) / transform.k;
        node.vx = 0;
        node.vy = 0;
        updatePositions();
      }});
      window.addEventListener('mouseup', () => {{ dragging = null; }});
    }}
    function resetFilters() {{
      searchInput.value = '';
      groupFilter.value = '';
      labelFilter.value = '';
      edgeFilter.value = '';
      selected = null;
      showDetails();
      updateVisibility();
      fitGraph();
    }}
    initFilters();
    layoutInitial();
    render();
    attachPanZoom();
    updateVisibility();
    showDetails();
    fitGraph();
    requestAnimationFrame(tick);
    searchInput.addEventListener('input', updateVisibility);
    groupFilter.addEventListener('change', updateVisibility);
    labelFilter.addEventListener('change', updateVisibility);
    edgeFilter.addEventListener('change', updateVisibility);
    document.getElementById('fitButton').addEventListener('click', fitGraph);
    document.getElementById('resetButton').addEventListener('click', resetFilters);
    window.addEventListener('resize', fitGraph);
  </script>
</body>
</html>
"""


def demo_graph(project_id: str) -> dict[str, Any]:
    nodes = [
        _node("endpoint:order-system:POST:/orders/{id}/approve", ["Endpoint", "Symbol"], {"projectId": project_id, "httpMethod": "POST", "path": "/orders/{id}/approve", "name": "POST /orders/{id}/approve"}, "src/main/java/com/company/order/OrderController.java", 18),
        _node("method:order-system:com.company.order.OrderController#approve(Long)", ["JavaMethod", "Method", "Symbol"], {"projectId": project_id, "name": "approve", "qualifiedName": "com.company.order.OrderController.approve"}, "src/main/java/com/company/order/OrderController.java", 18),
        _node("method:order-system:com.company.order.OrderService#approveOrder(Long)", ["JavaMethod", "Method", "Symbol"], {"projectId": project_id, "name": "approveOrder", "qualifiedName": "com.company.order.OrderService.approveOrder"}, "src/main/java/com/company/order/OrderService.java", 14),
        _node("method:order-system:com.company.order.OrderMapper#updateOrderStatus(Long,String)", ["JavaMethod", "Method", "Symbol"], {"projectId": project_id, "name": "updateOrderStatus", "qualifiedName": "com.company.order.OrderMapper.updateOrderStatus"}, "src/main/java/com/company/order/OrderMapper.java", 5),
        _node("mybatis:order-system:com.company.order.OrderMapper:updateOrderStatus", ["MyBatisStatement", "Symbol"], {"projectId": project_id, "namespace": "com.company.order.OrderMapper", "name": "updateOrderStatus", "statementType": "UPDATE"}, "src/main/resources/com/company/order/OrderMapper.xml", 2),
        _node("sql:order-system:com.company.order.OrderMapper:updateOrderStatus", ["SqlStatement", "Symbol"], {"projectId": project_id, "name": "updateOrderStatus", "statementType": "UPDATE", "parseStatus": "EXACT"}, "src/main/resources/com/company/order/OrderMapper.xml", 2),
        _node("table:order-system:UNKNOWN:TB_ORDER", ["Table", "DatabaseTable", "Symbol"], {"projectId": project_id, "schema": "UNKNOWN", "name": "TB_ORDER"}, None, None),
        _node("column:order-system:UNKNOWN:TB_ORDER:APPROVAL_STATUS", ["Column", "DatabaseColumn", "Symbol"], {"projectId": project_id, "schema": "UNKNOWN", "table": "TB_ORDER", "name": "APPROVAL_STATUS"}, None, None),
    ]
    relationships = [
        _edge(nodes[0]["id"], nodes[1]["id"], "HANDLED_BY", 1.0, "EXACT"),
        _edge(nodes[1]["id"], nodes[2]["id"], "CALLS", 0.9, "HIGH"),
        _edge(nodes[2]["id"], nodes[3]["id"], "CALLS", 0.9, "HIGH"),
        _edge(nodes[3]["id"], nodes[4]["id"], "EXECUTES", 1.0, "EXACT"),
        _edge(nodes[4]["id"], nodes[5]["id"], "EXECUTES", 1.0, "EXACT"),
        _edge(nodes[5]["id"], nodes[6]["id"], "WRITES_TO", 1.0, "EXACT"),
        _edge(nodes[6]["id"], nodes[7]["id"], "HAS_COLUMN", 1.0, "EXACT"),
        _edge(nodes[5]["id"], nodes[7]["id"], "WRITES_TO", 1.0, "EXACT"),
    ]
    return {
        "project_id": project_id,
        "source": "demo_graph",
        "nodes": nodes,
        "relationships": relationships,
        "statistics": {"node_count": len(nodes), "relationship_count": len(relationships)},
        "warnings": [],
    }


def _node(
    node_id: str,
    labels: list[str],
    properties: dict[str, Any],
    source_file: str | None,
    source_line: int | None,
) -> dict[str, Any]:
    evidence = None
    if source_file:
        evidence = {
            "source_file": source_file,
            "source_line": source_line,
            "extractor": "demo-graph-ui",
        }
    return {"id": node_id, "labels": labels, "properties": properties, "evidence": evidence}


def _edge(
    source_id: str,
    target_id: str,
    relationship_type: str,
    confidence: float,
    resolution: str,
) -> dict[str, Any]:
    return {
        "id": f"{source_id}|{relationship_type}|{target_id}",
        "source_id": source_id,
        "target_id": target_id,
        "relationship_type": relationship_type,
        "properties": {"confidence": confidence, "resolution": resolution},
        "confidence": confidence,
        "resolution": resolution,
        "evidence": {"extractor": "demo-graph-ui"},
    }
