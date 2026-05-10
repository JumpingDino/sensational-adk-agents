# D3.js Visualization Agent

An agent that, given input data, recommends and generates the best-suited D3.js visualization.

## How It Works

Send a JSON payload with a description of your data and the data itself. The agent analyzes the data structure and returns a self-contained HTML document with a D3.js chart.

The generated code is rendered inside a **sandboxed `<iframe>`** within the chat session, ensuring full CSS/JS isolation from the host page. Each chart message includes a **copy button** to grab the full source code and a **customization panel** to edit chart properties before copying.

## Input Format

```json
{
    "description": "A brief description of the data and what you want to visualize.",
    "data": {
        "column_a": ["value1", "value2", "..."],
        "column_b": [10, 20, "..."]
    }
}
```

| Field | Type | Required | Description |
|---|---|---|---|
| `description` | `string` | Yes | Context about the data and the desired visualization. |
| `data` | `object` | Yes | Key-value pairs where each key is a column name and each value is an array of entries. |

## Response Format

The agent returns a JSON object containing the full HTML document as a string:

```json
{
    "generatedHtml": "<!DOCTYPE html><html lang=\"en\"><head>...</head><body>...</body></html>"
}
```

| Field | Type | Description |
|---|---|---|
| `generatedHtml` | `string` | A self-contained HTML document with embedded D3.js code, ready to be rendered in an iframe via `srcdoc`. |

## Basic Example

Given the following input:

```json
{
    "description": "This is the data from last semester monthly active customers. Provide me a recommended visualization.",
    "data": {
        "date": ["2025-01-01", "2025-02-01", "2025-03-01", "2025-04-01", "2025-05-01", "2025-06-01"],
        "count_customers": [100, 120, 200, 150, 210, 240]
    }
}
```

The agent detects a time-series pattern and produces a **line chart**:

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Monthly Active Customers</title>
  <script src="https://d3js.org/d3.v7.min.js"></script>
  <style>
    body { font-family: sans-serif; display: flex; justify-content: center; margin: 0; padding: 16px; }
    .line { fill: none; stroke: steelblue; stroke-width: 2; }
    .dot { fill: steelblue; }
    .axis text { font-size: 12px; }
    .title { font-size: 16px; font-weight: bold; }
  </style>
</head>
<body>
  <svg id="chart"></svg>
  <script>
    const data = [
      { date: new Date("2025-01-01"), count: 100 },
      { date: new Date("2025-02-01"), count: 120 },
      { date: new Date("2025-03-01"), count: 200 },
      { date: new Date("2025-04-01"), count: 150 },
      { date: new Date("2025-05-01"), count: 210 },
      { date: new Date("2025-06-01"), count: 240 }
    ];

    const margin = { top: 40, right: 30, bottom: 50, left: 60 },
          width = 600 - margin.left - margin.right,
          height = 400 - margin.top - margin.bottom;

    const svg = d3.select("#chart")
      .attr("width", width + margin.left + margin.right)
      .attr("height", height + margin.top + margin.bottom)
      .append("g")
      .attr("transform", `translate(${margin.left},${margin.top})`);

    const x = d3.scaleTime()
      .domain(d3.extent(data, d => d.date))
      .range([0, width]);

    const y = d3.scaleLinear()
      .domain([0, d3.max(data, d => d.count)])
      .nice()
      .range([height, 0]);

    svg.append("g")
      .attr("transform", `translate(0,${height})`)
      .call(d3.axisBottom(x).tickFormat(d3.timeFormat("%b %Y")));

    svg.append("g").call(d3.axisLeft(y));

    const line = d3.line()
      .x(d => x(d.date))
      .y(d => y(d.count));

    svg.append("path")
      .datum(data)
      .attr("class", "line")
      .attr("d", line);

    svg.selectAll(".dot")
      .data(data)
      .enter().append("circle")
      .attr("class", "dot")
      .attr("cx", d => x(d.date))
      .attr("cy", d => y(d.count))
      .attr("r", 4);

    svg.append("text")
      .attr("class", "title")
      .attr("x", width / 2)
      .attr("y", -10)
      .attr("text-anchor", "middle")
      .text("Monthly Active Customers");
  </script>
</body>
</html>
```

## Embedding via Iframe

Since the agent's output is a **self-contained HTML document**, it is rendered inside the chat using a sandboxed `<iframe>` with the `srcdoc` attribute. This guarantees full isolation — no CSS leaks, no JS conflicts, and no ID collisions — even when multiple charts are displayed in the same session.

### How the host page renders a chart

The agent returns the generated HTML as a string in its response. The host page extracts it and passes it to an iframe for rendering:

```javascript
// 1. Call the agent API
const response = await fetch("/api/agent/visualize", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    description: "Monthly active customers from last semester.",
    data: {
      date: ["2025-01-01", "2025-02-01", "2025-03-01", "2025-04-01", "2025-05-01", "2025-06-01"],
      count_customers: [100, 120, 200, 150, 210, 240]
    }
  })
});

// 2. The agent responds with the generated HTML string
const { generatedHtml } = await response.json();

// 3. Render it inside the chat message
const chatMessage = document.getElementById("latest-message");
renderChart(generatedHtml, chatMessage);

// 4. Render the chart in a sandboxed iframe
function renderChart(html, container) {
  const iframe = document.createElement("iframe");
  iframe.srcdoc = html;
  iframe.sandbox = "allow-scripts";
  iframe.style.width = "100%";
  iframe.style.height = "450px";
  iframe.style.border = "1px solid #e2e8f0";
  iframe.style.borderRadius = "8px";
  container.appendChild(iframe);
}
```

### Why iframe with `srcdoc`

- **Full isolation**: each chart lives in its own document context, so styles and scripts never leak into the host page or other charts.
- **No ID collisions**: multiple charts can all use `id="chart"` without conflicts.
- **Zero refactoring**: the agent generates complete HTML documents as-is, no need to strip tags or scope selectors.
- **Security**: the `sandbox` attribute restricts the iframe's capabilities. `allow-scripts` enables D3.js execution while blocking top-level navigation, form submission, and other potentially unsafe actions.

### Chat message structure

Each agent response is displayed in the chat as follows:

```
┌─────────────────────────────────────────────────┐
│  📊 Rendered Chart Preview (iframe)             │
│ ┌─────────────────────────────────────────────┐ │
│ │                                             │ │
│ │            (D3.js chart)                    │ │
│ │                                             │ │
│ └─────────────────────────────────────────────┘ │
├─────────────────────────────────────────────────┤
│  ✏️ Customization Panel                         │
│                                                 │
│  Title:     [Monthly Active Customers  ]        │
│  X-Axis:    [Date                      ]        │
│  Y-Axis:    [Customers                 ]        │
│  Font Size: [14px ▾]                            │
│                                                 │
├─────────────────────────────────────────────────┤
│  </> Generated Code                    [ Copy ] │
│ ┌─────────────────────────────────────────────┐ │
│ │ <!DOCTYPE html>                             │ │
│ │ <html lang="en">                            │ │
│ │ ...                                         │ │
│ └─────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────┘
```

When a user edits a property in the customization panel, the host page updates the `srcdoc` of the iframe and regenerates the code block so that the preview and the copyable source always stay in sync.

## Customizable Properties

Before copying the code, users can edit the following chart properties through the UI. Changes are reflected in both the iframe preview and the generated code in real time.

| Property | Description | Example |
|---|---|---|
| `title` | The chart title displayed above the visualization. | `"Monthly Active Customers"` |
| `x_axis_label` | Label for the horizontal axis. | `"Date"` |
| `y_axis_label` | Label for the vertical axis. | `"Number of Customers"` |
| `font_size` | Base font size for all text elements (px). | `14` |
| `title_font_size` | Font size for the chart title (px). | `18` |
| `font_family` | Font family for all text elements. | `"Segoe UI, sans-serif"` |
| `color_scheme` | Primary color or palette used for the chart. | `"steelblue"` |
| `width` | Chart width in pixels. | `700` |
| `height` | Chart height in pixels. | `420` |
| `show_grid` | Whether to display background grid lines. | `true` |
| `show_legend` | Whether to display a legend (for multi-series data). | `true` |

## Recommended Chart Types

The agent selects the best visualization based on the data characteristics:

| Data Pattern | Recommended Chart |
|---|---|
| Time series (dates + numeric values) | Line chart |
| Categorical comparison | Bar chart |
| Part-of-whole relationships | Pie / Donut chart |
| Two numeric variables | Scatter plot |
| Distribution of values | Histogram |
| Hierarchical data | Treemap |
| Geographic data | Choropleth map |
| Correlation matrix | Heatmap |

## License

MIT
