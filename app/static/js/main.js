document.querySelectorAll('.copy-button').forEach(button => {
    let timeoutId;

    button.addEventListener('click', async () => {
        const copyIcon = button.querySelector('.js-clipboard-copy-icon');
        const checkIcon = button.querySelector('.js-clipboard-check-icon');
        const copiedText = button.querySelector('.js-clipboard-copied-text');

        const textToCopy = button.getAttribute('data-text-to-copy');

        try {
            await navigator.clipboard.writeText(textToCopy);

            clearTimeout(timeoutId);

            copyIcon.classList.add('d-none');
            checkIcon.classList.remove('d-none');
            copiedText.innerHTML = 'Copied!'
            copiedText.classList.remove('d-none');

            timeoutId = setTimeout(() => {
                copyIcon.classList.remove('d-none');
                checkIcon.classList.add('d-none');
                copiedText.innerHTML = ''
                copiedText.classList.add('d-none');
            }, 2000);

        } catch (err) {
            console.error('An error occurred while copying value to clipboard: ', err);
        }
    });
    button.addEventListener('mouseover', function () {
        const copiedText = button.querySelector('.js-clipboard-copied-text');
        if (copiedText.innerHTML === '') {
            copiedText.innerHTML = 'Copy code to clipboard'
            copiedText.classList.remove('d-none');
        }
    });
    button.addEventListener('mouseout', function () {
        const copiedText = button.querySelector('.js-clipboard-copied-text');
        if (copiedText.innerHTML === 'Copy code to clipboard') {
            copiedText.innerHTML = ''
            copiedText.classList.add('d-none');
        }
    });
});

let jsonTreeData = null
let checkboxes = [`isOptimizePi`, `isOptimizePiAverage`, `isOptimizeAlpha`, `isOptimizeBL`,
                  `isOptimizeBLPerBranch`, `isDoNotUseCoPAP`, `fileInteractiveTreeHtml`, `fileNewickTreePng`,
                  `fileBranchLengthModelsTsv`, `fileTableOfCoevolutionTsv`, `fileSimulatedDatasetsFastas`,
                  `fileBarplotOfCorrelationSvg`, `filePlotDistributionOfCorrelationSvg`,
                  `filePlotCorrelationByRateBinSvg`, `fileTableOfPosteriorRatesTsv`, `fileTableOfPearsonCorrelationTsv`,
                  `fileTableOfNodesTsv`, `fileBranchPositionProbabilitiesTsv`, `fileTableOfBranchesTsv`,
                  `fileLogLikelihoodTsv`, `fileTableOfAttributesTsv`, `fileTableOfParsimonyAndHomoplasyScores`,
                  `filePhylogeneticTreeNwk`, `fileAllNodesFasta`, `filePhylogeneticDistanceMatrixSvg`,
                  `fileSequenceIdentityMatrixSvg`, `fileBinaryMappingSvg`];
let lists = []
// null = no tree yet, true = rooted (kept as is), false = unrooted (rooting method / root leaf apply)
let treeIsRooted = null;
// Only the answer to the latest leaves request is used; older (slower) answers are ignored.
let leavesRequest = 0;
let leavesPending = false;
let objectsDependence = {
    'msaText': {'dependence': '', 'value': ''},
    'newickText': {'dependence': '', 'value': ''},
    'pi1': {'dependence': ['isOptimizePi', 'isOptimizePiAverage'], 'value': ''},
    'alpha': {'dependence': ['isOptimizeAlpha'], 'value': ''},
    'categoriesQuantity': {'dependence': '', 'value': ''},
    'coefficientBL': {'dependence': ['isOptimizeBL', 'isOptimizeBLPerBranch'], 'value': ''},
    'branchLengthMinBound': {'dependence': ['isOptimizeBL', 'isOptimizeBLPerBranch'], 'value': ''},
    'branchLengthMaxBound': {'dependence': ['isOptimizeBL', 'isOptimizeBLPerBranch'], 'value': ''},
    'probabilityLG': {'dependence': ['isDoNotUseCoPAP'], 'value': ''},
    'numberLG': {'dependence': ['isDoNotUseCoPAP'], 'value': ''},
    'numberDatasets': {'dependence': ['isDoNotUseCoPAP'], 'value': ''},
    'eMail': {'dependence': '', 'value': ''},
    'isOptimizePi': {'dependence': '', 'value': ''},
    'isOptimizePiAverage': {'dependence': '', 'value': ''},
    'isOptimizeAlpha': {'dependence': '', 'value': ''},
    'isOptimizeBL': {'dependence': '', 'value': ''},
    'isOptimizeBLPerBranch': {'dependence': '', 'value': ''},
    'isDoNotUseCoPAP': {'dependence': '', 'value': ''},
    'fileInteractiveTreeHtml': {'dependence': '', 'value': ''},
    'fileNewickTreePng': {'dependence': '', 'value': ''},
    'filePhylogeneticDistanceMatrixSvg': {'dependence': '', 'value': ''},
    'fileSequenceIdentityMatrixSvg': {'dependence': '', 'value': ''},
    'fileBinaryMappingSvg': {'dependence': '', 'value': ''},
    'fileBranchLengthModelsTsv': {'dependence': '', 'value': ''},
    'fileTableOfCoevolutionTsv': {'dependence': '', 'value': ''},
    'fileAllNodesFasta': {'dependence': '', 'value': ''},
    'fileSimulatedDatasetsFastas': {'dependence': '', 'value': ''},
    'fileBarplotOfCorrelationSvg': {'dependence': '', 'value': ''},
    'filePlotDistributionOfCorrelationSvg': {'dependence': '', 'value': ''},
    'filePlotCorrelationByRateBinSvg': {'dependence': '', 'value': ''},
    'fileTableOfPosteriorRatesTsv': {'dependence': '', 'value': ''},
    'fileTableOfPearsonCorrelationTsv': {'dependence': '', 'value': ''},
    'fileTableOfNodesTsv': {'dependence': '', 'value': ''},
    'fileBranchPositionProbabilitiesTsv': {'dependence': '', 'value': ''},
    'fileTableOfBranchesTsv': {'dependence': '', 'value': ''},
    'fileLogLikelihoodTsv': {'dependence': '', 'value': ''},
    'fileTableOfAttributesTsv': {'dependence': '', 'value': ''},
    'fileTableOfParsimonyAndHomoplasyScores': {'dependence': '', 'value': ''},
    'filePhylogeneticTreeNwk': {'dependence': '', 'value': ''},
    'rootingMethod': {'dependence': '', 'value': ''},
    'leaf': {'dependence': '', 'value': ''},
    'optimizationMethod': {'dependence': '', 'value': ''}
};

function validateInputEMail(id) {
    let currentElement = document.getElementById(id);
    if (currentElement.value.trim() === '') {
        currentElement.style.removeProperty('border-color');
    } else if (isEMailValid(currentElement.value)) {
        currentElement.style.borderColor = 'mediumseagreen';
    } else {
        currentElement.style.borderColor = 'orangered';
    }
}

function isEMailValid(value) {
    const EMAIL_REGEXP = /^(([^<>()[\].,;:\s@"]+(\.[^<>()[\].,;:\s@"]+)*)|(".+"))@(([^<>()[\].,;:\s@"]+\.)+[^<>()[\].,;:\s@"]{2,})$/iu;
    return EMAIL_REGEXP.test(value);
}

function getInteger(data) {
    let result = Math.trunc(Number(data) * 10)
    return result === 10 ? 9 : result
}

function getShownCharacter(cell) {
    return typeof cell === `string` && cell.endsWith(`)`) ? cell.charAt(cell.length - 2) : cell
}

function setVisibility(id = 'result', visible = true) {
    let element = document.getElementById(id)
    if (visible) {
        element.style.visibility = `visible`;
    } else {
        element.style.visibility = `hidden`;
    }

    return element
}

function setDisplay(id = 'result', visible = true) {
    let element = document.getElementById(id)
    if (visible) {
        element.style.display = `flex`;
    } else {
        element.style.display = `none`;
    }

    return element
}

function delayedWrapper(id = 'wrapper', visible = true, duration = 7500) {
    setWrapper(id, visible)
    setTimeout(() => {
        setWrapper(id, !visible)
    }, duration);
}

function setWrapper(id = 'wrapper', visible = true) {
    let wrapper = document.getElementById(id)
    setDisplay(id, visible)
    if (visible) {
        wrapper.innerHTML =
            `<div class="scroll-text text-info text-center">Scroll to down</div>
                <div class="aarrow one">
                    <div class="m-2">
                        <svg xmlns="http://www.w3.org/2000/svg" height='36px' viewBox="0 -960 960 960" width='36px' fill="lightskyblue">
                            <path d="m480-320 160-160-56-56-64 64v-168h-80v168l-64-64-56 56 160 160Zm0 240q-83 0-156-31.5T197-197q-54-54-85.5-127T80-480q0-83 31.5-156T197-763q54-54 127-85.5T480-880q83 0 156 31.5T763-763q54 54 85.5 127T880-480q0 83-31.5 156T763-197q-54 54-127 85.5T480-80Zm0-80q134 0 227-93t93-227q0-134-93-227t-227-93q-134 0-227 93t-93 227q0 134 93 227t227 93Zm0-320Z"/>
                        </svg>                    
                    </div>
                </div>
                <div class="aarrow two">
                    <div class="m-2">
                        <svg xmlns="http://www.w3.org/2000/svg" height='36px' viewBox="0 -960 960 960" width='36px' fill="lightskyblue">
                            <path d="m480-320 160-160-56-56-64 64v-168h-80v168l-64-64-56 56 160 160Zm0 240q-83 0-156-31.5T197-197q-54-54-85.5-127T80-480q0-83 31.5-156T197-763q54-54 127-85.5T480-880q83 0 156 31.5T763-763q54 54 85.5 127T880-480q0 83-31.5 156T763-197q-54 54-127 85.5T480-80Zm0-80q134 0 227-93t93-227q0-134-93-227t-227-93q-134 0-227 93t-93 227q0 134 93 227t227 93Zm0-320Z"/>
                        </svg>                    
                    </div>
                </div>
            </div>`
    } else {
        wrapper.innerHTML = ``
    }
}

function setLoader(id = 'result', loaderOn = true) {
    let loader = document.getElementById('loader')
    setVisibility(`result`, !loaderOn)

    if (loaderOn) {
        loader.innerHTML =
            `<div id="loaderCube" class="loaderCube m-9 d-flex gap-2">${'<span></span>'.repeat(4)}</div>`
        loader.classList.add("fixed-center")
    } else {
        loader.innerHTML = ``
        loader.classList.remove("fixed-center")
    }
}

function showAlert(message, duration = 6000, variant = 1) {
    showMessage(message, variant)
    setTimeout(() => {
        showMessage(``, -1);
    }, duration);
}

function validateInput(id, defaultValue){
    let currentElement = document.getElementById(id);
    let currentValue = Number(currentElement.value);
    let  minValue = Number(currentElement.min);
    let  maxValue = Number(currentElement.max);
    if (currentValue <= 0) {
        showAlert(`${currentElement.title}.`);
        currentElement.value = defaultValue;
    } else if (currentValue < minValue && currentValue > 0) {
        showAlert(`${currentElement.title}.`);
        currentElement.value = minValue;
    } else if (currentValue > maxValue) {
        showAlert(`${currentElement.title}.`);
        currentElement.value = maxValue;
    }
}

function loadExample(mode = 0) {
    let newickText = document.getElementById('newickText');
    let msaText = document.getElementById('msaText');
    showMessage(``, -1);

    fetch(`/get_exemple?mode=${mode}`, {
        method: 'GET',
    })
        .then(response => response.json())
        .then(data => {
            msaText.value = data.message[0];
            newickText.value = data.message[1];
            getLeaves('newickText');
        })
        .catch(error => {
            console.error(`Error:`, error);
            showAlert(error.message, 8000);
        });
}

function getNodeStyle(d, nodeType, mode = 0, sizeFactor = 1){
    const sizes = [
        Math.trunc(20 / sizeFactor),
        Math.trunc(15 / sizeFactor),
        Math.trunc(10 / sizeFactor)
    ];

    const sizes_with_side = [2 + sizes[0], 2 + sizes[1], 2 + sizes[2]];

    const answers = [
        ["crimson", "darkorange", "forestgreen"],
        ["coral", "gold", "limegreen"],
        sizes,
        sizes_with_side
    ];    if (nodeType === "root"){
        return answers[mode][0];
    }
    else if (d.children && nodeType !== "root") {
        return answers[mode][1];
    }
    else {
        return answers[mode][2];
    }
}

// Single-position view of the interactive tree: null = all positions, otherwise a POS (0-based, as in the tables).
let treePosition = null;
// Zoom / pan of the tree, kept while the same tree is redrawn in the same layout (e.g. another position).
let treeZoom = null;
let treeZoomRadial = null;
// Same colours as BinaryMapping.svg for the states; branch colours for the gain / loss events.
const POSITION_STATE_COLORS = {'1': `salmon`, '0': `snow`};
const POSITION_MISSING_COLOR = `silver`;
const POSITION_EVENT_COLORS = {'G': `forestgreen`, 'L': `crimson`, 'P': `lightsalmon`, 'A': `gainsboro`};
const POSITION_EVENT_NAMES = {'G': `gain`, 'L': `loss`, 'P': `presence kept`, 'A': `absence kept`};
// Branch labels give the gain / loss probability from this value on (the cut-off of BranchPositionProbabilities.tsv).
const POSITION_PROBABILITY_LABEL_MIN = 0.05;
// With one position shown, the rectangular tree starts this far right, so the legend does not cover it.
const POSITION_LEGEND_SPACE = 70;
// Hovering shows at most this many positions; longer tables make the browser stall. Clicking shows all of them.
const TOOLTIP_MAX_POSITIONS = 300;

function valueAtPosition(value, position) {
    return Array.isArray(value) ? value[position] : value;
}

// The node / branch record with every per-position list cut down to the one position.
function recordAtPosition(record, position) {
    const result = {};
    Object.entries(record).forEach(([key, value]) => {
        result[key] = Array.isArray(value) ? [value[position]] : value;
    });
    return result;
}

function getSequenceLength(jsonData = jsonTreeData) {
    return jsonData ? jsonData[6][`Sequence length`] : 0;
}

function setTreeControls(enabled = true) {
    const position = document.getElementById(`treePosition`);
    position.disabled = !enabled;
    position.max = enabled ? Math.max(getSequenceLength() - 1, 0) : ``;
    position.value = treePosition === null ? `` : treePosition;
    document.getElementById(`treePositionClear`).disabled = !enabled || treePosition === null;
    document.getElementById(`saveTreePng`).disabled = !enabled;
}

function setTreePosition(position = null) {
    treePosition = position;
    if (jsonTreeData !== null) {
        reDrawPhylogeneticTree();
    } else {
        setTreeControls(false);
    }
}

function onChangingTreePosition() {
    const element = document.getElementById(`treePosition`);
    const text = element.value.trim();
    if (text === ``) {
        setTreePosition(null);
        return;
    }
    const lastPosition = getSequenceLength() - 1;
    let position = Number(text);
    if (!Number.isInteger(position) || position < 0 || position > lastPosition) {
        showAlert(`The position must be a whole number from 0 to ${lastPosition} (POS, as in the result tables).`);
        position = Number.isFinite(position) ? Math.min(Math.max(Math.round(position), 0), lastPosition) : null;
    }
    setTreePosition(position);
}

function reDrawPhylogeneticTree() {
    if (jsonTreeData !== null){
        setVisibility(`result`, true);
        setLoader(`result`, false);
        showMessage(``, -1);
        document.getElementById(`tree`).innerText = ``;
        drawPhylogeneticTree(jsonTreeData);
    }
}

// Saves the tree exactly as shown (layout, zoom, selected position and its legend) as a PNG.
function saveTreeAsPng(pixelRatio = 3) {
    const svgElement = document.querySelector(`#tree svg`);
    if (!svgElement) {
        showAlert(`There is no tree to save yet.`);
        return;
    }
    const {width, height} = svgElement.getBoundingClientRect();
    const clone = svgElement.cloneNode(true);
    clone.setAttribute(`xmlns`, `http://www.w3.org/2000/svg`);
    clone.setAttribute(`width`, `${width}`);
    clone.setAttribute(`height`, `${height}`);
    clone.removeAttribute(`style`);
    const source = new XMLSerializer().serializeToString(clone);

    const image = new Image();
    image.onload = () => {
        const canvas = document.createElement(`canvas`);
        canvas.width = Math.round(width * pixelRatio);
        canvas.height = Math.round(height * pixelRatio);
        const context = canvas.getContext(`2d`);
        context.fillStyle = `white`;
        context.fillRect(0, 0, canvas.width, canvas.height);
        context.drawImage(image, 0, 0, canvas.width, canvas.height);
        canvas.toBlob(blob => {
            if (!blob) {
                showAlert(`The tree view could not be converted to PNG.`);
                return;
            }
            const url = URL.createObjectURL(blob);
            const link = document.createElement(`a`);
            link.href = url;
            link.download = treePosition === null ? `tree_view.png` : `tree_view_POS_${treePosition}.png`;
            document.body.appendChild(link);
            link.click();
            link.remove();
            setTimeout(() => URL.revokeObjectURL(url), 1000);
        }, `image/png`);
    };
    image.onerror = () => showAlert(`The tree view could not be converted to PNG.`);
    image.src = `data:image/svg+xml;charset=utf-8,${encodeURIComponent(source)}`;
}

function drawPositionLegend(svgRoot, origin, position) {
    const items = [
        ...Object.entries(POSITION_STATE_COLORS).map(([state, color]) => ({shape: `circle`, color, text: `state ${state}`})),
        {shape: `circle`, color: POSITION_MISSING_COLOR, text: `missing`},
        ...[`G`, `L`, `P`, `A`].map(event => ({shape: `line`, color: POSITION_EVENT_COLORS[event], text: POSITION_EVENT_NAMES[event]})),
    ];
    const rowHeight = 11;
    const legend = svgRoot.append(`g`)
        .attr(`class`, `position-legend`)
        .attr(`transform`, `translate(${origin[0] + 4}, ${origin[1] + 4})`);
    legend.append(`rect`)
        .attr(`width`, 92)
        .attr(`height`, rowHeight * (items.length + 1) + 10)
        .attr(`rx`, 4)
        .style(`fill`, `white`)
        .style(`fill-opacity`, .85)
        .style(`stroke`, `gainsboro`);
    legend.append(`text`)
        .attr(`x`, 6)
        .attr(`y`, 13)
        .style(`font-size`, `10px`)
        .style(`font-family`, `sans-serif`)
        .style(`font-weight`, `bold`)
        .style(`fill`, `black`)
        .text(`POS ${position}`);
    items.forEach((item, i) => {
        const y = 13 + rowHeight * (i + 1);
        if (item.shape === `circle`) {
            legend.append(`circle`)
                .attr(`cx`, 12)
                .attr(`cy`, y - 3)
                .attr(`r`, 4)
                .style(`fill`, item.color)
                .style(`stroke`, `steelblue`);
        } else {
            legend.append(`line`)
                .attr(`x1`, 6)
                .attr(`x2`, 18)
                .attr(`y1`, y - 3)
                .attr(`y2`, y - 3)
                .style(`stroke`, item.color)
                .style(`stroke-width`, 3);
        }
        legend.append(`text`)
            .attr(`x`, 24)
            .attr(`y`, y)
            .style(`font-size`, `9px`)
            .style(`font-family`, `sans-serif`)
            .style(`fill`, `black`)
            .text(item.text);
    });
}

function drawPhylogeneticTree(jsonData) {
    const margin = { top: 20, right: 40, bottom: 20, left: 40 };
    const width = 600 - margin.left - margin.right;
    const height = 400 - margin.top - margin.bottom;
    const cx = width * .5;
    const cy = height * .5;
    const radius = Math.min(cx, cy);
    let scale = .9;
    const sizeFactor = jsonData[3][`Size factor`]
    const isRadial = document.getElementById(`isRadialTree`);
    const showDistance = document.getElementById(`showDistanceToParent`);
    const isRadialTree = isRadial.checked;
    const showDistanceToParent = showDistance.checked;
    if (jsonData !== jsonTreeData) {
        treePosition = null;  // a new result starts with all positions
    }
    if (jsonData !== jsonTreeData || isRadialTree !== treeZoomRadial) {
        treeZoom = null;  // a new tree or another layout starts from the default view
    }
    treeZoomRadial = isRadialTree;
    jsonTreeData = jsonData
    const sequenceLength = jsonData[6][`Sequence length`];
    const position = treePosition;
    const byPosition = position !== null;
    setTreeControls(true);

    const nodeRecord = name => byPosition ? recordAtPosition(jsonData[1][name], position) : jsonData[1][name];
    const branchRecord = name => byPosition ? recordAtPosition(jsonData[4][name], position) : jsonData[4][name];
    const nodeState = name => getShownCharacter(valueAtPosition(jsonData[1][name][`Sequence`], position));
    const nodeFill = d => byPosition ? POSITION_STATE_COLORS[nodeState(d.data.name)] ?? POSITION_MISSING_COLOR
        : getNodeStyle(d, jsonData[1][d.data.name][`Node type`], 0, sizeFactor);
    const branchEvent = d => getShownCharacter(valueAtPosition(jsonData[1][d.target.data.name][`Ancestral Comparison`], position));
    const branchStroke = d => byPosition ? POSITION_EVENT_COLORS[branchEvent(d)] ?? `silver` : `silver`;
    const branchWidth = d => byPosition && [`G`, `L`].includes(branchEvent(d)) ? 3 : 1.5;
    const informationArguments = byPosition ? [1, position] : [sequenceLength, 0];

    const tree = d3.tree()
    if (isRadialTree) {
        tree.size([2 * Math.PI, radius])
            .separation((a, b) => (a.parent === b.parent ? 1 : 2) / a.depth);
    } else {
        tree.size([height, width - (byPosition ? POSITION_LEGEND_SPACE : 0)]);
    }

    const root = tree(d3.hierarchy(jsonData[0])
        .sort((a, b) => d3.ascending(a.data.name, b.data.name)));
    if (byPosition && !isRadialTree) {
        root.each(d => { d.y += POSITION_LEGEND_SPACE; });
    }

    const svgRoot = d3.select(`#tree`)
        .append(`svg`)
        .attr(`width`, width + margin.left + margin.right)
        .attr(`height`, height + margin.top + margin.bottom)
        .attr(`viewBox`, isRadialTree ? [-cx, -cy, width, height] : [0, 0, width, height])
        .attr(`style`, `width: 100%; height: 100%;`);
    const svg = svgRoot.append(`g`);
    const zoom = d3.zoom().on(`zoom`, function (event) {
        treeZoom = event.transform;
        svg.attr(`transform`, event.transform);
    });
    // The zoom starts from the default view, so the first drag / pinch no longer jumps.
    svgRoot.call(zoom)
        .call(zoom.transform, treeZoom ?? d3.zoomIdentity.translate(margin.left, margin.top).scale(scale));

    const links = svg.selectAll(`.link`)
        .data(root.links())
        .enter().append(`path`)
        .attr(`class`, `link`);
    links
        .attr(`d`, isRadialTree ? d3.linkRadial().angle(d => d.x).radius(d => d.y) : d3.linkHorizontal().x(d => d.y).y(d => d.x))
        .style(`fill`, `none`)
        .style(`stroke`, branchStroke)
        .style(`stroke-width`, branchWidth)
        .on(`mouseover`, function(event, d) {
            d3.select(this)
                .style(`stroke`, `maroon`)
            d3.select(`#tooltip`)
                .style(`left`, `${event.pageX + 10}px`)
                .style(`top`, `${event.pageY - 20}px`)
                .style(`opacity`, .9)
                .style(`visibility`,  `visible`)
                .html(drawInformation(branchRecord(d.target.data.name), jsonData[5][`List for sorting`], false, 1, ...informationArguments, TOOLTIP_MAX_POSITIONS));
        })
        .on(`mouseout`, function(event, d) {
            d3.select(this)
                .style(`stroke`, branchStroke(d))
            d3.select(`#tooltip`)
                .style(`opacity`, 0)
                .style(`visibility`,  `hidden`);
        })
        .on(`click`, function(event, d) {
            document.getElementById('branchInfo').innerHTML = drawInformation(branchRecord(d.target.data.name), jsonData[5][`List for sorting`], true, 1, ...informationArguments);
            delayedWrapper();
        });

    if (byPosition) {
        // Gain / loss probability of the position on each branch, just before the child node, where the branch is
        // straight. Rectangular tree: on the side away from the incoming curve (so sister branches' labels point
        // away from each other). Radial tree: running toward the centre, on the child's side of the circle. A white
        // outline keeps the numbers readable where a branch passes behind them.
        const branchProbabilities = d => {
            const branch = jsonData[4][d.target.data.name] ?? {};
            return [Number(valueAtPosition(branch[`Gain probability`], position)),
                    Number(valueAtPosition(branch[`Loss probability`], position))];
        };
        const branchLabel = d => {
            const [gain, loss] = branchProbabilities(d);
            const parts = [];
            if (gain >= POSITION_PROBABILITY_LABEL_MIN) parts.push(`G ${gain.toFixed(2)}`);
            if (loss >= POSITION_PROBABILITY_LABEL_MIN) parts.push(`L ${loss.toFixed(2)}`);
            return parts.join(` `);
        };
        const labelSize = Math.max(3, Math.trunc(10 / sizeFactor));
        // The distance to parent, when shown, sits just left of the node: keep the label one step further away.
        const labelShift = showDistanceToParent && !isRadialTree ? Math.trunc(5 / sizeFactor) : 0;
        const labelAbove = -Math.max(2, Math.trunc(3 / sizeFactor)) - labelShift;
        const childRadius = d => getNodeStyle(d.target, jsonData[1][d.target.data.name][`Node type`], 2, sizeFactor);
        const comesFromAbove = d => d.source.x < d.target.x;
        const onRightHalf = d => Math.sin(d.target.x) >= 0;
        const branchAnchor = d => isRadialTree
            ? d3.pointRadial(d.target.x, Math.max(d.target.y - childRadius(d) - 3, d.source.y))
            : [d.target.y - childRadius(d) - 3, d.target.x];
        svg.selectAll(`.branch-label`)
            .data(root.links().filter(d => branchLabel(d) !== ``))
            .enter().append(`text`)
            .attr(`class`, `branch-label`)
            .attr(`x`, d => branchAnchor(d)[0])
            .attr(`y`, d => branchAnchor(d)[1])
            .attr(`dy`, d => isRadialTree ? `.35em` : comesFromAbove(d) ? labelSize + labelShift : labelAbove)
            .style(`font-size`, labelSize)
            .style(`font-family`, `sans-serif`)
            .style(`font-weight`, `bold`)
            .style(`text-anchor`, d => !isRadialTree || onRightHalf(d) ? `end` : `start`)
            .style(`paint-order`, `stroke`)
            .style(`stroke`, `white`)
            .style(`stroke-width`, Math.max(1, labelSize / 3))
            .style(`stroke-linejoin`, `round`)
            .style(`pointer-events`, `none`)
            .style(`fill`, d => branchProbabilities(d)[0] >= branchProbabilities(d)[1]
                ? POSITION_EVENT_COLORS[`G`] : POSITION_EVENT_COLORS[`L`])
            .text(branchLabel);
        drawPositionLegend(svgRoot, isRadialTree ? [-cx, -cy] : [0, 0], position);
    }
    const nodes = svg.selectAll(`.node`)
        .data(root.descendants())
        .enter().append(`g`)
        .attr(`class`, `node`)
        .attr(`transform`, isRadialTree ? d => `rotate(${d.x * 180 / Math.PI - 90}) translate(${d.y},0)` : d => `translate(${d.y}, ${d.x})`);

    nodes
        .append(`circle`)
        .attr(`r`, d => getNodeStyle(d, jsonData[1][d.data.name][`Node type`], 2, sizeFactor))
        .style(`fill`, nodeFill)
        .style(`stroke`, `steelblue`)
        .style(`stroke-width`, 2)
        .on(`mouseover`, function(event, d) {
            d3.select(this)
                .style(`fill`, byPosition ? nodeFill(d) : getNodeStyle(d, jsonData[1][d.data.name][`Node type`], 1, sizeFactor))
                .attr(`r`, getNodeStyle(d, jsonData[1][d.data.name][`Node type`], 3, sizeFactor))
            d3.select(`#tooltip`)
                .style(`left`, `${event.pageX + 10}px`)
                .style(`top`, `${event.pageY - 20}px`)
                .style(`opacity`, .9)
                .style(`visibility`,  `visible`)
                .html(drawInformation(nodeRecord(d.data.name), jsonData[2][`List for sorting`], false, 0, ...informationArguments, TOOLTIP_MAX_POSITIONS));
        })
        .on(`mouseout`, function(event, d) {
            d3.select(this)
                .style(`fill`, nodeFill(d))
                .attr(`r`, getNodeStyle(d, jsonData[1][d.data.name][`Node type`], 2, sizeFactor))
            d3.select(`#tooltip`)
                .style(`opacity`, 0)
                .style(`visibility`,  `hidden`);
        })
        .on(`click`, function(event, d) {
            document.getElementById('nodeInfo').innerHTML = drawInformation(nodeRecord(d.data.name), jsonData[2][`List for sorting`], true, 0, ...informationArguments);
            delayedWrapper();
        });

    if (byPosition) {
        // State of the position above each node; for ancestral nodes also the probability of that state.
        nodes
            .append(`text`)
            .attr(`class`, `node-state-label`)
            .style(`font-size`, Math.max(3, Math.trunc(10 / sizeFactor)))
            .style(`font-family`, `sans-serif`)
            .style(`text-anchor`, `middle`)
            .style(`pointer-events`, `none`)
            .style(`fill`, `dimgray`)
            .attr(`dy`, d => -getNodeStyle(d, jsonData[1][d.data.name][`Node type`], 2, sizeFactor) - 2)
            .text(d => {
                const record = jsonData[1][d.data.name];
                const state = valueAtPosition(record[`Sequence`], position);
                if (d.children) {
                    const probability = Number(valueAtPosition(record[`Probability coefficient`], position));
                    return Number.isFinite(probability) ? `${state} (${probability.toFixed(2)})` : `${state}`;
                }
                return `${state}`;
            });
    }

    nodes
        .append(`text`)
        .style(`font-size`, d => !d.children ? Math.trunc(12 / sizeFactor) : Math.trunc(16 / sizeFactor))
        .style(`font-family`, `Verdana`)
        .style(`text-anchor`, d => d.children ? `start` : `start`)
        .style(`font-weight`, d => !d.children ? `normal` : `bold`)
        .style(`fill`, function(d) {
            if (jsonData[1][d.data.name][`Node type`] === `root`) { return `maroon` }
            else if (jsonData[1][d.data.name][`Node type`] === `node`) { return `navy` }
            else { return `black` }
        })
        .attr(`dy`, d => !d.children ? Math.trunc(3 / sizeFactor) : Math.trunc(6 / sizeFactor))
        .attr(`dx`, d => !d.children ? Math.trunc(18 / sizeFactor) : Math.trunc(24 / sizeFactor))
        .text(d => d.data.name);
    if (showDistanceToParent) {
        nodes
            .append(`text`)
            .style(`font-size`, Math.trunc(10 / sizeFactor))
            .style(`font-family`, `sans-serif`)
            .style(`text-anchor`, `end`)
            .style(`font-weight`, `normal`)
            .style(`fill`, `darkcyan`)
            .attr(`dy`, d => !d.children ? Math.trunc(3 / sizeFactor) : Math.trunc(6 / sizeFactor))
            .attr(`dx`, d => !d.children ? -Math.trunc(18 / sizeFactor) : -Math.trunc(24 / sizeFactor))
            .text(d => jsonData[1][d.data.name][`Node type`] !== `root` ? `[${parseFloat(d.data.distance)}]` : ``);
    }
    // Branch labels on top of the nodes (in the radial tree the middle of a short branch can be under a node).
    svg.selectAll(`.branch-label`).raise();
}

function processError(error) {
    setVisibilityLoader(false);
    setAccessibility(``, false);
    onChangingRootingMethod();
    setVisibility(`result`, false);
    console.log(`Error:`, error);
    typeof error === "object" && error.hasOwnProperty("message") ? showAlert(error.message, 8000) : showAlert(error, 8000);
}

// sequenceLength columns are shown, numbered from firstIndex (a single position: sequenceLength 1, firstIndex POS).
function drawInformation(jsonData, sortingList, summary = true, mode = 0, sequenceLength = 0, firstIndex = 0,
                         maxPositions = Infinity) {
    const fullColorList = ['crimson', 'orangered', 'darkorange', 'gold', 'yellowgreen', 'forestgreen', 'mediumturquoise',
        'dodgerblue', 'slateblue', 'darkviolet'];
    const shortColorList = {'A': 'crimson', 'L': 'darkorange', 'G': 'forestgreen', 'P': 'slateblue'}
    const headersForShortColorList = ['Ancestral Comparison', ]
    const informationObjects = ['Node', 'Branch']
    let table;
    let result = '';

    sortingList.forEach(header => {
        let value = ``;
        let jsonValue = jsonData[header];
        result += `<tr><th class="p-2 w-auto tborder-2">${header}</th>`;
        if (typeof jsonValue === 'object' && !headersForShortColorList.includes(header))
            {Object.values(jsonValue).slice(0, maxPositions).forEach(i => {
                value += `<td style="color: ${fullColorList[getInteger(getShownCharacter(i))]}" class="w-auto text-center">${i}</td>`;
                })
            }
        else if (typeof jsonValue === 'object' && headersForShortColorList.includes(header))
            {Object.values(jsonValue).slice(0, maxPositions).forEach(i => {
                value += `<td style="color: ${shortColorList[getShownCharacter(i)]}" class="w-auto text-center">${i}</td>`;
        }
            )}
        else {value = `<td class="w-auto text-center">${jsonValue}</td>`}
        result += `<th class="p-2 w-auto">${value}</th></tr>`;
    });

    result += `<tr>`;
    if (sequenceLength > 0) {
        result += `<th class="p-2 w-auto tborder-2">Index</th>`;
        result += `<th class="p-2 w-auto"></th>`;
        for (let i = 0; i < Math.min(sequenceLength, maxPositions); i++) {
            result += `<td style="color: darkcyan"  class="w-auto text-center">${firstIndex + i}</td>`;
        }
    }
    result += `</tr>`;
    if (sequenceLength > maxPositions) {
        result += `<tr><td colspan="2" class="p-2 w-auto text-secondary">Positions 0-${maxPositions - 1} of ${sequenceLength}; click for all of them.</td></tr>`;
    }

    if (summary) {
        table = `<details open>
        <summary class="w-100 form-control btn btn-outline-success bg-success-subtle text-success border-0 rounded-pill">
        <span class="arrow">▼</span>
        ${informationObjects[mode]} information
        </summary><table class="w-97 m-3 p-4 h7">${result}</table></details>`
    } else {
        table = `<table class="w-60 h8">${result}</table>`;
    }
    return table;
}

function drawErrorMessage(jsonData) {
    let result = `<div class="w-100 m-0 alert-dismissible d-flex opacity-85 gap-2 flex-column justify-content-center alert alert-danger text-break text-center border-0 rounded-pill">${jsonData}</div>`
    document.getElementById('errorMessage').innerHTML = result;
    return result;
}

function drawLogLikelihood(jsonData) {
    let result = `<div class="w-100 flex-row form-control btn btn-outline-success bg-success-subtle text-success border-0 rounded-pill" 
        onclick="copyValue('logLikelihoodValue', 7)" title="click here to copy the value of log-likelihood to the clipboard">
        Log-likelihood of the phylogenetic tree: <input id="logLikelihoodValue" title="click here to copy the value of log-likelihood to the clipboard" 
        class="btn btn-outline-success bg-success-subtle border-0 p-0 fw-semibold" onclick="copyValue(this.id, 7)" name="Log-likelihood of the phylogenetic tree" type="submit" value="${jsonData[0]}"/> 
    </div>`
    document.getElementById('logLikelihood').innerHTML = result;
    return result;
}

async function copyValue(id, variant = 5) {
    let element = document.getElementById(id)
    try {
        await navigator.clipboard.writeText(element.value);
        showAlert(`${element.name} successfully copied to clipboard<br><br>${element.value}`, 7000, variant);
    } catch (err) {
        showAlert(`An error occurred while copying tree log-likelihood: ${err}`);
    }
}

function getInsideParentheses(str) {
    const match = str.match(/\(([^)]+)\)/);
    return match ? match[1] : str;
}

function drawFileList(jsonData) {
    let container = ``;
    if (Array.isArray(jsonData)) {
        console.log('NEW data version detected (list-compatible)');
        jsonData.forEach(file => {
            const downloadBtn = `<a class="w-auto mw-auto form-control bg-secondary-subtle btn btn-warning zoomable-element border-1 rounded-pill" href="${file['download_url']}" target="_blank">download</a>`
            const viewBtn = `<a class="w-auto mw-auto form-control bg-secondary-subtle btn btn-info zoomable-element border-1 rounded-pill" href="${file['view_url']}" target="_blank">view</a>`

            const note = file['note'] ? `${file['note']}` : ``;

            container += `<div class="grid-container-2" title="${note}">
                    <div class="p-1 w-auto text-secondary">${file['name']}</div>
                    <div class="p-1 w-auto">${downloadBtn}</div>
                    <div class="p-1 w-auto">${viewBtn}</div>
                </div>`;
        });
    } else if (typeof jsonData === 'object' && jsonData !== null) {
        console.log('OLD data version detected (dict-compatible)');
        Object.entries(jsonData)
            .sort(([keyA], [keyB]) => {
                const bracketA = getInsideParentheses(keyA);
                const bracketB = getInsideParentheses(keyB);
                const bracketComparison = bracketA.localeCompare(bracketB);

                return bracketComparison !== 0 ? bracketComparison : keyA.toLowerCase().localeCompare(keyB.toLowerCase());
            })
            .forEach(([key, value]) => {
                container += `<div class="grid-container-2">
                        <div class="p-1 w-auto text-secondary">${key}</div>
                        <div class="p-1 w-auto">${value[0]}</div>
                        <div class="p-1 w-auto">${value[1]}</div>
                    </div>`;
            });}
    let fileList = `<details open>
        <summary class="w-100 form-control btn btn-outline-success bg-success-subtle text-success border-0 rounded-pill">
        <span class="arrow">▼</span>
        View/Download Results
        </summary>
            <div class="grid-container my-2">
                ${container}
            </div>
        </details>`;

    document.getElementById('fileList').innerHTML = fileList;
    return fileList;
}

function showResponse(jsonData, mode = 0) {
    const actions = ['draw_tree', 'compute_likelihood_of_tree', 'create_all_file_types']
    const dictActions = {'draw_tree': drawPhylogeneticTree, 'compute_likelihood_of_tree': drawLogLikelihood, 'create_all_file_types': drawFileList}

    document.getElementById('title').innerHTML = jsonData['title'];
    completeFormFilling(jsonData['form_data']);


    if (mode === 0) {
        Object.entries(dictActions).forEach(([key, func]) => func(jsonData[key]));
    } else if (mode === -1) {
        delete dictActions.create_all_file_types
        dictActions.error_message = drawErrorMessage
        Object.entries(dictActions).forEach(([key, func]) => func(jsonData[key]));
        delayedWrapper()
    } else {
        dictActions[actions[mode-1]](jsonData[actions[mode-1]]);
        delayedWrapper()
    }

    setVisibility(`result`, true);
    // Rebuild the leaf list from the tree now in the form, keeping the job's chosen root leaf.
    getLeaves(`newickText`, (jsonData['form_data'] ?? {})['leaf'] ?? ``);
}

async function getJobResult(processID) {
    const response = await fetch(`/job_status/${processID}`, {method: `GET`});
    console.log(response)
    return await response.json();
}

// Large MSA / tree texts are gzipped and sent as file parts of the normal multipart form, so the request
// stays under the reverse proxy's body-size limit (nginx 1 MB). The server decompresses them in
// app/http_utils.py:read_form. A gzip-encoded request body ('Content-Encoding: gzip') is NOT used: the
// TAU firewall rejects it with a 404 "Support-Page". Small texts and browsers without
// CompressionStream are sent as plain text fields, as before.
async function buildRequestOptions(formData, minSize = 64 * 1024, fields = [`newickText`, `msaText`]) {
    if (typeof CompressionStream === `undefined`) {
        return {method: `POST`, body: formData};
    }
    for (const field of fields) {
        const text = formData.get(field);
        if (typeof text !== `string` || text.length < minSize) {
            continue;
        }
        const stream = new Blob([text]).stream().pipeThrough(new CompressionStream(`gzip`));
        const compressed = await new Response(stream).blob();
        formData.set(field, new Blob([compressed], {type: `application/gzip`}), `${field}.gz`);
    }
    return {method: `POST`, body: formData};
}

async function makeRequest(absolutePath, formData, mode) {
    setVisibilityLoader(true);
    setAccessibility(``, true);
    setVisibility(`result`, false);

    try {
        const response = await fetch(absolutePath, await buildRequestOptions(formData));
        if (response.status === 413) {
            throw new Error(`The uploaded data is too large for the server (HTTP 413 Request Entity Too Large).`);
        }
        if (!(response.headers.get(`Content-Type`) ?? ``).includes(`application/json`)) {
            throw new Error(`The server rejected the request (HTTP ${response.status}). ` +
                `If this keeps happening, please contact us with the time of the request.`);
        }
        const data = await response.json();
        if (data.success) {
            const { processID } = data.data;

            const interval = setInterval(async () => {
                let jobResult = await getJobResult(processID);
                console.log(jobResult.status);

                if ([`failed`, `finished`].includes(jobResult.status)) {
                    clearInterval(interval);
                    setVisibilityLoader(false);
                    setAccessibility(``, false);
                    onChangingRootingMethod();
                    if (jobResult.status === `failed`) {
                        setVisibility(`result`, false);
                        showMessage(jobResult.error ?? `The job failed.`, 1);
                    } else {
                        showResponse(jobResult.result, mode);
                    }
                }
            }, 5000);
        } else {
            processError(data.error);
        }
    } catch (error) {
        processError(error);
    }
}

function makeTree(mode = 0) {
    const newickText = document.getElementById(`newickText`);
    const msaText = document.getElementById(`msaText`);
    const categoriesQuantity = document.getElementById(`categoriesQuantity`);
    const alpha = document.getElementById(`alpha`);
    const pi1 = document.getElementById(`pi1`);
    const coefficientBL = document.getElementById(`coefficientBL`);
    const probabilityLG = document.getElementById(`probabilityLG`);
    const branchLengthMinBound = document.getElementById(`branchLengthMinBound`);
    const branchLengthMaxBound = document.getElementById(`branchLengthMaxBound`);
    const numberLG = document.getElementById(`numberLG`);
    const numberDatasets = document.getElementById(`numberDatasets`);
    const eMail = document.getElementById(`eMail`);
    const isOptimizePi = document.getElementById(`isOptimizePi`)
    const isOptimizePiAverage = document.getElementById(`isOptimizePiAverage`)
    const isOptimizeAlpha = document.getElementById(`isOptimizeAlpha`)
    const isOptimizeBL = document.getElementById(`isOptimizeBL`)
    const isOptimizeBLPerBranch = document.getElementById(`isOptimizeBLPerBranch`)
    const isDoNotUseCoPAP = document.getElementById(`isDoNotUseCoPAP`)
    const fileInteractiveTreeHtml = document.getElementById(`fileInteractiveTreeHtml`)
    const fileNewickTreePng = document.getElementById(`fileNewickTreePng`)
    const filePhylogeneticDistanceMatrixSvg = document.getElementById(`filePhylogeneticDistanceMatrixSvg`)
    const fileSequenceIdentityMatrixSvg = document.getElementById(`fileSequenceIdentityMatrixSvg`)
    const fileBinaryMappingSvg = document.getElementById(`fileBinaryMappingSvg`)
    const fileBranchLengthModelsTsv = document.getElementById(`fileBranchLengthModelsTsv`)
    const fileTableOfCoevolutionTsv = document.getElementById(`fileTableOfCoevolutionTsv`)
    const fileAllNodesFasta = document.getElementById(`fileAllNodesFasta`)
    const fileSimulatedDatasetsFastas = document.getElementById(`fileSimulatedDatasetsFastas`)
    const fileBarplotOfCorrelationSvg = document.getElementById(`fileBarplotOfCorrelationSvg`)
    const filePlotDistributionOfCorrelationSvg = document.getElementById(`filePlotDistributionOfCorrelationSvg`)
    const filePlotCorrelationByRateBinSvg = document.getElementById(`filePlotCorrelationByRateBinSvg`)
    const fileTableOfPosteriorRatesTsv = document.getElementById(`fileTableOfPosteriorRatesTsv`)
    const fileTableOfPearsonCorrelationTsv = document.getElementById(`fileTableOfPearsonCorrelationTsv`)
    const fileTableOfNodesTsv = document.getElementById(`fileTableOfNodesTsv`)
    const fileBranchPositionProbabilitiesTsv = document.getElementById(`fileBranchPositionProbabilitiesTsv`)
    const fileTableOfBranchesTsv = document.getElementById(`fileTableOfBranchesTsv`)
    const fileLogLikelihoodTsv = document.getElementById(`fileLogLikelihoodTsv`)
    const fileTableOfAttributesTsv = document.getElementById(`fileTableOfAttributesTsv`)
    const fileTableOfParsimonyAndHomoplasyScores = document.getElementById(`fileTableOfParsimonyAndHomoplasyScores`)
    const filePhylogeneticTreeNwk = document.getElementById(`filePhylogeneticTreeNwk`)
    const rootingMethod = document.getElementById(`rootingMethod`);
    const leaf = document.getElementById(`leaf`);
    const optimizationMethod = document.getElementById(`optimizationMethod`).value.trim();

    const formData = new FormData();
    formData.append(`newickText`, newickText.value.trim());
    formData.append(`msaText`, msaText.value.trim());
    formData.append(`categoriesQuantity`, categoriesQuantity.value.trim());
    formData.append(`alpha`, alpha.value.trim());
    formData.append(`pi1`, pi1.value.trim());
    formData.append(`coefficientBL`, coefficientBL.value.trim());
    formData.append(`probabilityLG`, probabilityLG.value.trim());
    formData.append(`numberLG`, numberLG.value.trim());
    formData.append(`numberDatasets`, numberDatasets.value.trim());
    formData.append(`eMail`, eMail.value.trim());
    formData.append(`isOptimizePi`, `${+isOptimizePi.checked}`);
    formData.append(`isOptimizePiAverage`, `${+isOptimizePiAverage.checked}`);
    formData.append(`isOptimizeAlpha`, `${+isOptimizeAlpha.checked}`);
    formData.append(`isOptimizeBL`, `${+isOptimizeBL.checked}`);
    formData.append(`isDoNotUseCoPAP`, `${+isDoNotUseCoPAP.checked}`);
    formData.append(`fileInteractiveTreeHtml`, `${+fileInteractiveTreeHtml.checked}`);
    formData.append(`fileNewickTreePng`, `${+fileNewickTreePng.checked}`);
    formData.append(`fileTableOfCoevolutionTsv`, `${+fileTableOfCoevolutionTsv.checked}`);
    formData.append(`fileSimulatedDatasetsFastas`, `${+fileSimulatedDatasetsFastas.checked}`);
    formData.append(`fileBarplotOfCorrelationSvg`, `${+fileBarplotOfCorrelationSvg.checked}`);
    formData.append(`filePlotDistributionOfCorrelationSvg`, `${+filePlotDistributionOfCorrelationSvg.checked}`);
    formData.append(`filePlotCorrelationByRateBinSvg`, `${+filePlotCorrelationByRateBinSvg.checked}`);
    formData.append(`fileTableOfPosteriorRatesTsv`, `${+fileTableOfPosteriorRatesTsv.checked}`);
    formData.append(`fileTableOfPearsonCorrelationTsv`, `${+fileTableOfPearsonCorrelationTsv.checked}`);
    formData.append(`fileTableOfNodesTsv`, `${+fileTableOfNodesTsv.checked}`);
    formData.append(`fileBranchPositionProbabilitiesTsv`, `${+fileBranchPositionProbabilitiesTsv.checked}`);
    formData.append(`fileTableOfBranchesTsv`, `${+fileTableOfBranchesTsv.checked}`);
    formData.append(`fileLogLikelihoodTsv`, `${+fileLogLikelihoodTsv.checked}`);
    formData.append(`fileTableOfAttributesTsv`, `${+fileTableOfAttributesTsv.checked}`);
    formData.append(`fileTableOfParsimonyAndHomoplasyScores`, `${+fileTableOfParsimonyAndHomoplasyScores.checked}`);
    formData.append(`filePhylogeneticTreeNwk`, `${+filePhylogeneticTreeNwk.checked}`);
    formData.append(`rootingMethod`, rootingMethod.value.trim());
    formData.append(`leaf`, leaf.value.trim());
    formData.append(`isOptimizeBLPerBranch`, `${+isOptimizeBLPerBranch.checked}`);
    formData.append(`fileBranchLengthModelsTsv`, `${+fileBranchLengthModelsTsv.checked}`);
    formData.append(`branchLengthMinBound`, branchLengthMinBound.value.trim());
    formData.append(`branchLengthMaxBound`, branchLengthMaxBound.value.trim());
    formData.append(`fileAllNodesFasta`, `${+fileAllNodesFasta.checked}`);
    formData.append(`filePhylogeneticDistanceMatrixSvg`, `${+filePhylogeneticDistanceMatrixSvg.checked}`);
    formData.append(`fileSequenceIdentityMatrixSvg`, `${+fileSequenceIdentityMatrixSvg.checked}`);
    formData.append(`fileBinaryMappingSvg`, `${+fileBinaryMappingSvg.checked}`);
    formData.append(`optimizationMethod`, optimizationMethod.value.trim());

    jsonTreeData = null

    let absolutePath = ['/execute_all_actions', `/draw_tree`, `/compute_likelihood_of_tree`, '/create_all_file_types'][mode];

    makeRequest(absolutePath, formData, mode)
        .then(() => console.log(`a request was sent to '${absolutePath.slice(1)}'`))
        .catch(error => console.error(error));
}

// Latest file read per text area: a slow read of an earlier (big) file must not overwrite a newer choice.
let fileReads = {};

function uploadFile(textAreaId = `newickText`, textFileId = `newickTextFile`) {
    const textFile = document.getElementById(textFileId).files[0];
    const textArea = document.getElementById(textAreaId);
    if (!textFile) {
        return;
    }
    fileReads[textAreaId]?.abort();
    const reader = new FileReader();
    fileReads[textAreaId] = reader;
    if (textAreaId === `newickText`) {
        // The old tree's leaves are no longer valid while the new file is being read.
        leavesRequest += 1;
        treeIsRooted = null;
        leavesPending = true;
        setLeafOptions([]);
        onChangingRootingMethod();
    }

    reader.onload = function(event) {
        if (fileReads[textAreaId] !== reader) {
            return;
        }
        delete fileReads[textAreaId];
        textArea.value = event.target.result.trim();
        if (textAreaId === `newickText`) {
            getLeaves(textAreaId);
        }
    };
    reader.onerror = function() {
        if (fileReads[textAreaId] !== reader) {
            return;
        }
        delete fileReads[textAreaId];
        if (textAreaId === `newickText`) {
            leavesPending = false;
            onChangingRootingMethod();
        }
        showAlert(`Could not read the file ${textFile.name}.`, 8000);
    };
    reader.readAsText(textFile);
}

function readJson(id = `jsonFile`) {
    let jsonFile = document.getElementById(id).files[0];
    let actions = ['execute_all_actions', 'draw_tree', 'compute_likelihood_of_tree', 'create_all_file_types'];
    const promise = new Promise((resolve) => {
        const reader = new FileReader();
        reader.onload = function () {
                resolve(reader.result);
            }
            reader.readAsText(jsonFile);
        });
        promise.then(/** string */ jsonString => {
            /** @type {any} */
            const jsonObject = JSON.parse(jsonString);
            showResponse(jsonObject, actions.indexOf(jsonObject['action_name']))
    });
}

function setVisibilityLoader(visible = true) {
    setLoader('result', visible)
    document.getElementById('tree').innerText = ``;
    setTreeControls(false);
    document.getElementById('branchInfo').innerText = ``;
    document.getElementById('nodeInfo').innerText = ``;
    document.getElementById('logLikelihood').innerText = ``;
    document.getElementById('fileList').innerText = ``;
    showMessage(``, -1);
}

// function getRandomLogo(maxValue = 4) {
//     let randomValue = Math.floor(Math.random() * maxValue) + 1;
//     document.getElementById(`logo`).innerText = `{{nwt.logo(${randomValue})}}`;
// }
//
function gedIdentifiers(id = ``) {
    if (!!id) {
        return [id];
    } else {
        return [`theButton`, `theСleaningButton`, `theExampleButton`, `msaText`, `msaTextFile`, `newickText`,
            `newickTextFile`, 'alpha', `categoriesQuantity`, `pi1`, `coefficientBL`, `branchLengthMinBound`,
            `branchLengthMaxBound`, `probabilityLG`, `numberLG`, `numberDatasets`, `eMail`, `isOptimizePi`,
            `isOptimizePiAverage`, `isOptimizeAlpha`, `isOptimizeBL`, `isOptimizeBLPerBranch`, `isDoNotUseCoPAP`,
            `fileInteractiveTreeHtml`, `fileNewickTreePng`, `filePhylogeneticDistanceMatrixSvg`,
            `fileSequenceIdentityMatrixSvg`, `fileBinaryMappingSvg`, `fileTableOfCoevolutionTsv`,
            `fileBranchLengthModelsTsv`, `fileSimulatedDatasetsFastas`, `fileBarplotOfCorrelationSvg`,
            `filePlotDistributionOfCorrelationSvg`, `filePlotCorrelationByRateBinSvg`, `fileTableOfPosteriorRatesTsv`,
            `fileTableOfPearsonCorrelationTsv`, `fileTableOfNodesTsv`, `fileBranchPositionProbabilitiesTsv`,
            `fileTableOfBranchesTsv`, `fileLogLikelihoodTsv`, `fileTableOfAttributesTsv`,
            `fileTableOfParsimonyAndHomoplasyScores`, `filePhylogeneticTreeNwk`, `fileAllNodesFasta`, 'rootingMethod',
            'leaf', 'optimizationMethod'];
    }
}

function completeFormFilling(formData) {
    Object.entries(objectsDependence).forEach(([id, info]) => {
        let element = document.getElementById(id);
        if (checkboxes.includes(id)) {
            element.checked = Boolean(formData[id]) ?? false;
        } else if (lists.includes(id)) {
            let htmlContent = '';
            let formDataElement = formData[id] ?? [];
            formDataElement.forEach(listItem => {
              if (Array.isArray(listItem)) {
                htmlContent += `<option value="${listItem[0]}">${listItem[1]}</option>`;
              } else {
                htmlContent += `<option value="${listItem}"></option>`;
              }
            });
            element.innerHTML = htmlContent
        } else {
            element.value = formData[id] ?? '';
        }
        let disabled = 0
        Object.entries(info['dependence']).forEach((checkboxId) => formData[checkboxId[1]] ? disabled += 1 : disabled += 0);
        element.disabled = Boolean(disabled)
    });
}

function setLeafOptions(leaves = [], selected = ``) {
    const leaf = document.getElementById(`leaf`);
    leaf.innerHTML = ``;
    leaf.add(new Option(leaves.length ? `Choose a leaf…` : `Add a tree first`, ``));
    leaves.forEach(name => leaf.add(new Option(name, name)));
    leaf.value = leaves.includes(selected) ? selected : ``;
}

function setRootingStatus() {
    const status = document.getElementById(`rootingStatus`);
    const messages = {
        'null': `Add a tree to see whether it needs rooting. A rooted tree is always kept as is.`,
        'true': `The tree is rooted: its root will be kept as is.`,
        'false': `The tree is unrooted: choose a rooting method, or a specific leaf to root on.`,
    };
    status.innerText = leavesPending ? `Reading the tree…` : messages[String(treeIsRooted)];
}

// Fetches the leaves of the tree currently in the form (never cached) and whether it is already rooted.
function getLeaves(id = `newickText`, selectedLeaf = ``) {
    const element = document.getElementById(id);
    const formData = new FormData();
    formData.append(id, element.value.trim());
    const request = ++leavesRequest;
    treeIsRooted = null;
    leavesPending = Boolean(element.value.trim());
    setLeafOptions([]);
    onChangingRootingMethod();
    showMessage(``, -1);

    if (!leavesPending) {
        return;
    }
    buildRequestOptions(formData)
        .then(options => fetch(`/get_leaves`, options))
        .then(response => {
            if (!(response.headers.get(`Content-Type`) ?? ``).includes(`application/json`)) {
                throw new Error(`Could not read the leaves of the tree: the server answered HTTP ${response.status}.`);
            }
            return response.json();
        })
        .then(data => {
            if (!data.message.success) {
                throw new Error(data.message.error.message);
            }
            return data.message.data;
        })
        .then(data => {
            if (request !== leavesRequest) {
                return;  // a newer tree was loaded meanwhile
            }
            leavesPending = false;
            treeIsRooted = data.rooted;
            setLeafOptions(data.leaves, selectedLeaf);
            onChangingRootingMethod();
        })
        .catch(error => {
            if (request !== leavesRequest) {
                return;
            }
            leavesPending = false;
            showAlert(error.message, 8000);
            onChangingRootingMethod();
        });
}

// Rooted tree: both choices are locked (the root is kept). Unrooted: the method is free (default midpoint)
// and the leaf list is enabled only for "Specific root (outgroup leaf)".
function onChangingRootingMethod() {
    const rootingMethod = document.getElementById(`rootingMethod`);
    const leaf = document.getElementById(`leaf`);
    if (treeIsRooted) {
        rootingMethod.value = `midpoint`;
        leaf.value = ``;
    }
    rootingMethod.disabled = treeIsRooted === true;
    leaf.disabled = treeIsRooted !== false || rootingMethod.value !== `outgroup`;
    if (leaf.disabled) {
        leaf.value = ``;
    }
    setRootingStatus();
}

document.addEventListener(`DOMContentLoaded`, () => {
    // The browser may restore the tree text on reload; re-read its leaves instead of trusting old ones.
    if (document.getElementById(`newickText`)?.value.trim()) {
        getLeaves(`newickText`);
    }
});

function onLoadResultsFiles(id) {
    let element = document.getElementById(id);
    if (id === 'isOptimizeBLPerBranch') {setDisplay('blockFileBranchLengthModelsTsv', element.checked === true);}
    if (id === 'isOptimizeBL') {setDisplay('blockFileBranchLengthModelsTsv', document.getElementById('isOptimizeBLPerBranch').checked);}
}

function onChangingCheckbox(id, value) {
    let element = document.getElementById(id);
    let checkboxesAccessibilityGroups = {
        'pi1': ['isOptimizePi', 'isOptimizePiAverage'],
        'alpha': ['isOptimizeAlpha'],
        'coefficientBL': ['isOptimizeBL', 'isOptimizeBLPerBranch'],
        'probabilityLG': ['isDoNotUseCoPAP'],
        'numberLG': ['isDoNotUseCoPAP'],
        'numberDatasets': ['isDoNotUseCoPAP'],
        'branchLengthMinBound': ['isOptimizeBL'],
        'branchLengthMaxBound': ['isOptimizeBL']
    };
    let checkboxesAccessibilityGroupsNot = {
        'branchLengthMinBound': ['isOptimizeBLPerBranch'],
        'branchLengthMaxBound': ['isOptimizeBLPerBranch']
    };
    let checkboxesDisplayGroups = {
        'blockFileTableOfPosteriorRatesTsv': ['isDoNotUseCoPAP'],
        'blockFileTableOfPearsonCorrelationTsv': ['isDoNotUseCoPAP'],
        'blockFileSimulatedDatasetsFastas': ['isDoNotUseCoPAP'],
        'blockFileTableOfCoevolutionTsv': ['isDoNotUseCoPAP'],
        'blockFileBarplotOfCorrelationSvg': ['isDoNotUseCoPAP'],
        'blockFilePlotDistributionOfCorrelationSvg': ['isDoNotUseCoPAP'],
        'blockFilePlotCorrelationByRateBinSvg': ['isDoNotUseCoPAP']};
    if (checkboxes.includes(id)) {
        Object.entries(checkboxesAccessibilityGroups).forEach(([key, valueList]) => {
            if (valueList.includes(id)) {
                valueList.forEach(elementId => id !== elementId ? document.getElementById(elementId).checked = false : element.checked = Boolean(value));
                setAccessibility(key, key in checkboxesAccessibilityGroupsNot ? true : element.checked);
            }
        });
        Object.entries(checkboxesAccessibilityGroupsNot).forEach(([key, valueList]) => {
            if (valueList.includes(id)) {
                valueList.forEach(elementId => id !== elementId ? document.getElementById(elementId).checked = false : element.checked = Boolean(value));
                setAccessibility(key, !element.checked);
            }
        });
        Object.entries(checkboxesDisplayGroups).forEach(([key, valueList]) => {
            if (valueList.includes(id)) {
                valueList.forEach(elementId => id !== elementId ? document.getElementById(elementId).checked = false : element.checked = Boolean(value));
                setDisplay(key, !element.checked);
            }
        });
        onLoadResultsFiles(id);
    } else {
        element.value = value;
    }
}

function setAccessibility(id = ``, value = null) {
    let elementIdentifiers = gedIdentifiers(id);
    elementIdentifiers.forEach(elementId => {
        let element = document.getElementById(elementId);
        if (value === null) {
            element.disabled = !element.disabled;
        } else {
            element.disabled = value;
        }
    })
}

function showMessage(message = null, variant = 1) {
    let alerts = document.getElementById('alerts');
    let elementNames = [`divInfo`, `divDanger`, `divWarning`, `divSuccess`, `divSecondary`, `divLight`, `divDark`, `divPrimary`];
    let classes = [`fixed-center`, `h-30`, `w-30`];
    classes.forEach(currentClass => {
        if (variant >= 0) {
            alerts.classList.add(currentClass);
        } else {
            alerts.classList.remove(currentClass);
        }
    });
    for (let i = 0; i < elementNames.length; i++) {
        let visible = variant === i;
        let element = setVisibility(elementNames[i], visible);
        element.innerHTML = visible ? message : ``;
    }
}

function formCleaning(args) {
    let elementNames = {'value': [`newickText`, `msaText`, `eMail`],
        'innerHTML': [`tree`, `branchInfo`, `nodeInfo`, `logLikelihood`, `fileList`]};
    for (let i = 0; i < elementNames.value.length; i++) {
        document.getElementById(elementNames.value[i]).value = ``;
    }
    for (let i = 0; i < elementNames.innerHTML.length; i++) {
        document.getElementById(elementNames.innerHTML[i]).innerHTML = ``;
    }
    jsonTreeData = null;
    treePosition = null;
    setTreeControls(false);
    Object.entries(args).forEach(([key, value]) => {
        document.getElementById(key).value = value;
    });
    // Forget chosen files and any read / leaves request still in flight.
    [`msaTextFile`, `newickTextFile`].forEach(fileId => document.getElementById(fileId).value = ``);
    Object.values(fileReads).forEach(reader => reader.abort());
    document.getElementById(`title`).innerHTML = `Gain Loss Mapping Engine`;
    setVisibility(`result`, false);
    fileReads = {};
    leavesRequest += 1;
    leavesPending = false;
    treeIsRooted = null;
    setLeafOptions([]);
    onChangingRootingMethod();
    showMessage(``, -1);
}
//
// function sendReports() {
//     showMessage(``, -1);
//
//     fetch(`/send_reports`, {
//         method: 'GET',
//     })
//         .then(response => response.json())
//         .then(data => {
//             showAlert(data.message, 8000, 0);
//         })
//         .catch(error => {
//             console.error(`Error:`, error);
//             showAlert(error.message, 8000);
//         });
// }
