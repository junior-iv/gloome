from app.http_utils import *
from gloome.consts import *


def read_file(file_path: str) -> str:
    full_file_name = f'{INITIAL_DATA_DIR}/{file_path}'
    with open(full_file_name, 'r', encoding='utf-8') as f:
        return f.read().strip()


file_number = 1
kwargs = {'msaText': read_file(f'msa/patternMSA{file_number}.msa'),
          'newickText': read_file(f'tree/newickTree{file_number}.tree'),
          'optimizationMethod': DEFAULT_ARGUMENTS.optimization_method,
          'optimizationMethods': DEFAULT_ARGUMENTS.optimization_methods,
          'isOptimizePi': int(DEFAULT_ARGUMENTS.is_optimize_pi),
          'isOptimizePiAverage': int(DEFAULT_ARGUMENTS.is_optimize_pi_average),
          'isOptimizeAlpha': int(DEFAULT_ARGUMENTS.is_optimize_alpha),
          'isOptimizeBL': int(DEFAULT_ARGUMENTS.is_optimize_bl),
          'isOptimizeBLPerBranch': int(DEFAULT_ARGUMENTS.is_optimize_bl_per_branch),
          'isDoNotUseCoPAP': int(DEFAULT_ARGUMENTS.is_do_not_use_copap),
          'fileInteractiveTreeHtml': int(DEFAULT_ARGUMENTS.file_interactive_tree_html),
          'fileNewickTreePng': int(DEFAULT_ARGUMENTS.file_newick_tree_png),
          'filePhylogeneticDistanceMatrixSvg': int(DEFAULT_ARGUMENTS.file_phylogenetic_distance_matrix_svg),
          'fileSequenceIdentityMatrixSvg': int(DEFAULT_ARGUMENTS.file_sequence_identity_matrix_svg),
          'fileBinaryMappingSvg': int(DEFAULT_ARGUMENTS.file_binary_mapping_svg),
          'fileBranchLengthModelsTsv': int(DEFAULT_ARGUMENTS.file_branch_length_models_tsv),
          'fileTableOfCoevolutionTsv': int(DEFAULT_ARGUMENTS.file_table_of_coevolution_tsv),
          'fileSimulatedDatasetsFastas': int(DEFAULT_ARGUMENTS.file_simulated_datasets_fastas),
          'fileBarplotOfCorrelationSvg': int(DEFAULT_ARGUMENTS.file_barplot_of_correlation_svg),
          'filePlotDistributionOfCorrelationSvg': int(DEFAULT_ARGUMENTS.file_plot_distribution_of_correlation_svg),
          'filePlotCorrelationByRateBinSvg': int(DEFAULT_ARGUMENTS.file_plot_correlation_by_rate_bin_svg),
          'fileTableOfPosteriorRatesTsv': int(DEFAULT_ARGUMENTS.file_table_of_posterior_rates_tsv),
          'fileTableOfPearsonCorrelationTsv': int(DEFAULT_ARGUMENTS.file_table_of_pearson_correlation_tsv),
          'fileTableOfNodesTsv': int(DEFAULT_ARGUMENTS.file_table_of_nodes_tsv),
          'fileBranchPositionProbabilitiesTsv': int(DEFAULT_ARGUMENTS.file_branch_position_probabilities_tsv),
          'fileTableOfBranchesTsv': int(DEFAULT_ARGUMENTS.file_table_of_branches_tsv),
          'fileLogLikelihoodTsv': int(DEFAULT_ARGUMENTS.file_log_likelihood_tsv),
          'fileTableOfAttributesTsv': int(DEFAULT_ARGUMENTS.file_table_of_attributes_tsv),
          'fileTableOfParsimonyAndHomoplasyScores':
              int(DEFAULT_ARGUMENTS.file_table_of_parsimony_and_homoplasy_scores_tsv),
          'filePhylogeneticTreeNwk': int(DEFAULT_ARGUMENTS.file_phylogenetic_tree_nwk),
          'fileAllNodesFasta': int(DEFAULT_ARGUMENTS.file_all_nodes_fasta),
          'numberDatasets': DEFAULT_ARGUMENTS.number_datasets,
          'numberLG': DEFAULT_ARGUMENTS.number_lg,
          'probabilityLG': DEFAULT_ARGUMENTS.probability_lg,
          'coefficientBL': DEFAULT_ARGUMENTS.coefficient_bl,
          'branchLengthMinBound': DEFAULT_ARGUMENTS.branch_length_min_bound,
          'branchLengthMaxBound': DEFAULT_ARGUMENTS.branch_length_max_bound,
          'pi1': DEFAULT_ARGUMENTS.pi_1,
          'alpha': DEFAULT_ARGUMENTS.alpha,
          'categoriesQuantity': DEFAULT_ARGUMENTS.categories_quantity,
          'eMail': REPORT_RECEIVERS[-1] if REPORT_RECEIVERS else '',
          'rootingMethod': DEFAULT_ARGUMENTS.rooting_method,
          'leaf': DEFAULT_ARGUMENTS.leaf,
          'rootingMethods': DEFAULT_ARGUMENTS.rooting_methods,
          'leaves': DEFAULT_ARGUMENTS.leaves}

start_background_job(mode=MODE[3:4], **kwargs)
