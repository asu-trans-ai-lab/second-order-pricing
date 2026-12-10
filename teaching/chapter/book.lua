-- Pandoc filter: the book's run-in heads (Illustration, Note, Proposition, Proof, Example, Exercise, Solution,
-- Algorithm) for both outputs, LaTeX and HTML, from fenced divs such as  ::: {.illustration n="3" sub="TCSPP (cont.)"}
local is_latex = FORMAT:match("latex") ~= nil

local function raw(s)
  return pandoc.RawBlock(is_latex and "latex" or "html", s)
end

local function esc(s)
  return (s:gsub("&", "&amp;"):gsub("<", "&lt;"):gsub(">", "&gt;"))
end

-- put inlines in front of the first paragraph of a div
local function lead(el, inlines)
  local first = el.content[1]
  if first and (first.t == "Para" or first.t == "Plain") then
    local new = pandoc.List(inlines)
    new:insert(pandoc.Space())
    new:extend(first.content)
    first.content = new
  else
    el.content:insert(1, pandoc.Para(inlines))
  end
end

-- put an end mark after the last paragraph
local function trail(el, inl)
  local last = el.content[#el.content]
  if last and (last.t == "Para" or last.t == "Plain") then
    last.content:insert(pandoc.Space())
    last.content:insert(inl)
  end
end

function Div(el)
  local c, a = el.classes, el.attributes
  local n, sub = a["n"] or "", a["sub"] or ""
  if c:includes("illustration") or c:includes("example") then
    local kind = c:includes("illustration") and "Illustration" or "Example"
    if is_latex then
      el.content:insert(1, raw("\\runhead{" .. kind .. " " .. n .. "}{" .. sub .. "}"))
      el.content:insert(raw("\\medskip"))
      return el.content
    end
    el.content:insert(1, raw('<p class="ihead"><em>' .. kind .. " " .. n .. "</em> <strong>" .. esc(sub) .. "</strong></p>"))
    return el
  elseif c:includes("note") then
    lead(el, {pandoc.Emph({pandoc.Str("Note " .. n .. " (" .. sub .. ".)")})})
    if is_latex then
      el.content:insert(1, raw("\\par\\medskip"))
      el.content:insert(raw("\\medskip"))
      return el.content
    end
    return el
  elseif c:includes("prop") then
    local label = (a["kind"] or "Proposition") .. " " .. n .. (sub ~= "" and (" (" .. sub .. ")") or "") .. "."
    lead(el, {pandoc.Strong({pandoc.Str(label)})})
    if is_latex then
      el.content:insert(1, raw("\\par\\medskip\\begin{itshape}"))
      el.content:insert(raw("\\end{itshape}\\par\\smallskip"))
      return el.content
    end
    return el
  elseif c:includes("proof") then
    lead(el, {pandoc.Emph({pandoc.Str("Proof.")})})
    if is_latex then
      trail(el, pandoc.RawInline("latex", "\\hfill$\\mdlgwhtsquare$"))
      el.content:insert(raw("\\medskip"))
      return el.content
    end
    trail(el, pandoc.RawInline("html", '<span class="qed">□</span>'))
    return el
  elseif c:includes("exercise") then
    if is_latex then
      el.content:insert(1, raw("\\exhead{" .. n .. "}{" .. sub .. "}"))
      return el.content
    end
    el.content:insert(1, raw('<p class="exhead"><b>' .. n .. "</b> " .. esc(sub) .. "</p>"))
    return el
  elseif c:includes("solution") then
    lead(el, {pandoc.Strong({pandoc.Str(n .. ".")})})
    if is_latex then return el.content end
    return el
  elseif c:includes("algo") then
    local title = a["title"] or "Algorithm"
    if is_latex then
      el.content:insert(1, raw("\\par\\medskip\\noindent\\rule{\\linewidth}{0.8pt}\\\\[-2pt]\\noindent\\textbf{" ..
        title .. "}\\\\[-6pt]\\noindent\\rule{\\linewidth}{0.4pt}"))
      el.content:insert(raw("\\noindent\\rule{\\linewidth}{0.8pt}\\par\\medskip"))
      return el.content
    end
    el.content:insert(1, raw('<p class="algohead">' .. esc(title) .. "</p>"))
    return el
  elseif c:includes("acronyms") then
    if is_latex then
      el.content:insert(1, raw("\\subsection*{Notation}"))
      el.content:insert(raw("\\addtocounter{table}{-1}"))
      return el.content
    end
    el.content:insert(1, raw('<p class="acrohead">Notation</p>'))
    return el
  end
end
