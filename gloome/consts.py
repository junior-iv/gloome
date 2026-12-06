from os import getenv, chdir
from sys import argv
from typing import List, Tuple, Union
from dotenv import load_dotenv
from types import FunctionType, MethodType
from pathlib import Path
from urllib import parse
from importlib.resources import files

from gloome.tree.tree import Tree
from gloome.services.service_functions import (check_data, execute_all_actions, recompile_json, OPTIMIZATION_METHODS,
                                               FILE_LIST, FILE_NAME_DICTIONARY, read_file, loads_json, create_file)

load_dotenv()
MODE = ['draw_tree', 'compute_likelihood_of_tree', 'create_all_file_types', 'execute_all_actions']
ROOTING_METHODS = [('mad', 'Minimal Ancestor Deviation'),
                   ('mvr', 'Minimum Variance Rooting'),
                   ('midpoint', 'Midpoint Rooting'),
                   ('outgroup', 'Outgroup Rooting'),
                   ]
IS_PRODUCTION = True
MAX_CONTENT_LENGTH = 16 * 1000 * 1000 * 1000
PREFIX = '/'
APPLICATION_ROOT = PREFIX
DEBUG = not IS_PRODUCTION

PREFERRED_URL_SCHEME = 'https'
WEBSERVER_NAME_CAPITAL = 'Gloome'
WEBSERVER_NAME = 'gloome.tau.ac.il'
WEBSERVER_URL = f'{PREFERRED_URL_SCHEME}://{WEBSERVER_NAME}'
RESULTS_URL = parse.urljoin(WEBSERVER_URL, 'results')
LOG_URL = WEBSERVER_URL

WEBSERVER_TITLE = '<b>GLOOME Server - Gain Loss Mapping Engine</b>'
MODULE_LOAD = 'module load mamba/mamba-1.5.8'

GLOOME = Path('/gloome')
BIN_DIR = GLOOME if GLOOME.exists() else Path.cwd()
RESULTS_DIR = BIN_DIR.joinpath('results')
IN_DIR = RESULTS_DIR.joinpath('in')
OUT_DIR = RESULTS_DIR.joinpath('out')
LOGS_DIR = BIN_DIR.joinpath('logs')
TMP_DIR = BIN_DIR.joinpath('tmp')

ENV = BIN_DIR.joinpath('.env')

ENVIRONMENT_DIR = BIN_DIR.joinpath('gloome_env2')
ENVIRONMENT_ACTIVATE = f'mamba activate {ENVIRONMENT_DIR}'

GLOOME_DIR = files('gloome')
DATA_DIR = GLOOME_DIR.joinpath('data')
INITIAL_DATA_DIR = DATA_DIR.joinpath('initial_data')

MSA_FILE_NAME = 'msa_file.msa'
TREE_FILE_NAME = 'tree_file.tree'

UNDER_CONSTRUCTION = 0
SECRET_KEY = ''
TOKEN = ''
ACCOUNT = ''
PARTITION = ''
USE_OLD_SUBMITER = 0

LOGIN_NODE_URLS = ''
USER_NAME = ''
USER_ID = ''
USER_PASSWORD = ''
ADMIN_EMAIL = ''
SMTP_SERVER = ''
SMTP_PORT = 0
REPORT_RECEIVERS = []

DEV_EMAIL = ''
ADMIN_USER_NAME = ''
ADMIN_PASSWORD = ''
SEND_EMAIL_DIR_IBIS = ''
OWNER_EMAIL = ''
REQUEST_WAITING_TIME = 20
REQUESTS_DAYS_NUMBER = 3
REQUESTS_HOURS_NUMBER = 72
FILE_RETENTION_DAYS = 90

if ENV.exists():
    UNDER_CONSTRUCTION = int(getenv('UNDER_CONSTRUCTION', UNDER_CONSTRUCTION))
    SECRET_KEY = getenv('SECRET_KEY', SECRET_KEY)
    TOKEN = getenv('TOKEN', TOKEN)
    ACCOUNT = getenv('ACCOUNT', ACCOUNT)
    PARTITION = getenv('PARTITION', PARTITION)
    USE_OLD_SUBMITER = int(getenv('USE_OLD_SUBMITER', USE_OLD_SUBMITER))

    LOGIN_NODE_URLS = getenv('LOGIN_NODE_URLS', LOGIN_NODE_URLS)
    USER_NAME = getenv('USER_NAME', USER_NAME)
    USER_ID = getenv('USER_ID', USER_ID)
    USER_PASSWORD = getenv('USER_PASSWORD', USER_PASSWORD)
    ADMIN_EMAIL = getenv('ADMIN_EMAIL', ADMIN_EMAIL)
    SMTP_SERVER = getenv('SMTP_SERVER', SMTP_SERVER)
    SMTP_PORT = int(getenv('SMTP_PORT', SMTP_PORT))
    REPORT_RECEIVERS = getenv('REPORT_RECEIVERS', REPORT_RECEIVERS).split()

    DEV_EMAIL = getenv('DEV_EMAIL', DEV_EMAIL)
    ADMIN_USER_NAME = getenv('ADMIN_USER_NAME', ADMIN_USER_NAME)
    ADMIN_PASSWORD = getenv('ADMIN_PASSWORD', ADMIN_PASSWORD)
    SEND_EMAIL_DIR_IBIS = getenv('SEND_EMAIL_DIR_IBIS', SEND_EMAIL_DIR_IBIS)
    OWNER_EMAIL = getenv('OWNER_EMAIL', OWNER_EMAIL)
    REQUEST_WAITING_TIME = int(getenv('REQUEST_WAITING_TIME', REQUEST_WAITING_TIME))
    REQUESTS_DAYS_NUMBER = int(getenv('REQUESTS_DAYS_NUMBER', REQUESTS_DAYS_NUMBER))
    REQUESTS_HOURS_NUMBER = int(getenv('REQUESTS_HOURS_NUMBER', REQUESTS_HOURS_NUMBER))
    FILE_RETENTION_DAYS = int(getenv('FILE_RETENTION_DAYS', FILE_RETENTION_DAYS))

REQUESTS_NUMBER = max((REQUESTS_DAYS_NUMBER * 24), REQUESTS_HOURS_NUMBER) * 60 * 60 / REQUEST_WAITING_TIME


class Actions:

    def __init__(self, **attributes):
        if attributes:
            for key, value in attributes.items():
                if type(value) in (FunctionType, MethodType):
                    setattr(self, key, value)


class CalculatedArgs:
    err_list: List[Union[Tuple[str, ...], str]]

    def __init__(self, **attributes):
        self.err_list = []
        if attributes:
            for key, value in attributes.items():
                setattr(self, key, value)


class DefaultArgs:
    def __init__(self, **attributes):
        if attributes:
            for key, value in attributes.items():
                setattr(self, key, value)

    def get(self, attribute_name, default=None):
        if hasattr(self, attribute_name):
            return getattr(self, attribute_name)
        else:
            return default

    def update(self, *args, **kwargs) -> None:
        if kwargs:
            for key, value in kwargs.items():
                setattr(self, key, value)
        if args:
            for arg in args:
                if isinstance(arg, dict):
                    for key, value in arg.items():
                        setattr(self, key, value)


COMMAND_LINE = argv

DEFAULT_FORM_ARGUMENTS = {
    'categories_quantity': 4,
    'alpha': 0.5,
    'pi_1': 0.5,
    'coefficient_bl': 1.0,
    'branch_length_min_bound': 0.0001,
    'branch_length_max_bound': 2.0,
    'probability_lg': 0.5,
    'number_lg': 1,
    'number_datasets': 100,
    'e_mail': '',
    'rooting_method': ROOTING_METHODS[2][0],
    'rooting_methods': ROOTING_METHODS,
    'leaf': '',
    'leaves': [],
    'is_optimize_pi': True,
    'is_optimize_pi_average': False,
    'is_optimize_alpha': True,
    'is_optimize_bl': True,
    'is_optimize_bl_per_branch': False,
    'optimization_method': OPTIMIZATION_METHODS[0][0],
    'optimization_methods': OPTIMIZATION_METHODS,
    'is_do_not_use_copap': False,
    'file_interactive_tree_html': False,
    'file_newick_tree_png': False,
    'file_branch_length_models_tsv': True,
    'file_table_of_coevolution_tsv': True,
    'file_simulated_datasets_fastas': True,
    'file_barplot_of_correlation_svg': True,
    'file_plot_distribution_of_correlation_svg': True,
    'file_plot_correlation_by_rate_bin_svg': True,
    'file_table_of_posterior_rates_tsv': True,
    'file_table_of_pearson_correlation_tsv': True,
    'file_table_of_nodes_tsv': True,
    'file_branch_position_probabilities_tsv': True,
    'file_table_of_branches_tsv': True,
    'file_log_likelihood_tsv': True,
    'file_table_of_attributes_tsv': True,
    'file_table_of_parsimony_and_homoplasy_scores_tsv': True,
    'file_phylogenetic_tree_nwk': True,
    'file_all_nodes_fasta': True,
    'file_phylogenetic_distance_matrix_svg': True,
    'file_sequence_identity_matrix_svg': True,
    'file_binary_mapping_svg': True
}

DEFAULT_ARGUMENTS = DefaultArgs(**{
    'with_internal_nodes': True,
    'sep': '\t'
    })

DEFAULT_ARGUMENTS.update(DEFAULT_FORM_ARGUMENTS)

ACTIONS = Actions(**{
                     'del_bootstrap_values': Tree.del_bootstrap_values,
                     'check_data': check_data,
                     'set_root': Tree.set_root,
                     'check_tree': Tree.rename_nodes,
                     'set_tree_data': Tree.set_tree_data,
                     'calculate_tree': Tree.calculate_tree,
                     'calculate_ancestral_sequence': Tree.calculate_ancestral_sequence,
                     'calculate_correlation': Tree.calculate_correlation,
                     'execute_all_actions': execute_all_actions,
                     'recompile_json': recompile_json
                     })

VALIDATION_ACTIONS = {
    'del_bootstrap_values': True,
    'check_data': True,
    'set_root': True,
    'check_tree': True
    }

DEFAULT_ACTIONS = {
    'set_tree_data': True,
    'calculate_tree': False,
    'calculate_ancestral_sequence': False,
    'calculate_correlation': False,
    'execute_all_actions': False
    }

MAIN_ACTIONS = {'compute_likelihood_of_tree': False,
                'draw_tree': False,
                'create_all_file_types': False}

CALCULATED_ARGS = CalculatedArgs(**{
                                    'file_path': None,
                                    'newick_text': None,
                                    'msa': None,
                                    'newick_tree': None
                                    })

USAGE = '''\tRequired parameters:
\t\t--msa_file <type=str>
\t\t\tSpecify the msa filepath.
\t\t--tree_file <type=str>
\t\t\tSpecify the newick filepath.
\tOptional parameters:
\t\t--out_dir <type=str>
\t\t\tSpecify the outdir path.
\t\t--process_id <type=str>
\t\t\tSpecify a process ID or it will be generated automatically.
\t\t--mode <type=str>
\t\t\tSpecify execution mode. Possible options: 
\t\t\t('draw_tree', 'compute_likelihood_of_tree', 'create_all_file_types', 'execute_all_actions'). 
\t\t\tDefault is {'execute_all_actions'}.
\t\t--with_internal_nodes <type=int> 
\t\t\tSpecify the tree has internal nodes. Default is 1.
\t\t--categories_quantity <type=int>
\t\t\tSpecify categories quantity. Default is 4.
\t\t--alpha <type=float>
\t\t\tSpecify alpha. Default is 0.5.
\t\t--pi_1 <type=float> 
\t\t\tSpecify pi_1. Default is 0.5.
\t\t--coefficient_bl <type=float> 
\t\t\tSpecify coefficient_bl. Default is 1.0.
\t\t--branch_length_min_bound <type=float> 
\t\t\tSpecify branch_length_min_bound. Default is 0.0001.
\t\t--branch_length_max_bound <type=float> 
\t\t\tSpecify branch_length_max_bound. Default is 2.0.
\t\t--probability_lg <type=float> 
\t\t\tSpecify probability_lg. Default is 0.5.
\t\t--number_lg <type=int> 
\t\t\tSpecify number_lg. Default is 1.
\t\t--number_datasets <type=int> 
\t\t\tSpecify number_datasets. Default is 100.
\t\t--is_do_not_use_copap <type=int> 
\t\t\tSpecify is_do_not_use_copap. Default is 0.
\t\t--is_optimize_pi <type=int> 
\t\t\tSpecify is_optimize_pi. Default is 1.
\t\t--is_optimize_pi_average <type=int> 
\t\t\tSpecify is_optimize_pi_average. Default is 0.
\t\t--is_optimize_alpha <type=int> 
\t\t\tSpecify is_optimize_alpha. Default is 1.
\t\t--is_optimize_bl <type=int> 
\t\t\tSpecify is_optimize_bl. Default is 1.
\t\t--is_optimize_bl_per_branch <type=int> 
\t\t\tSpecify is_optimize_bl_per_branch. Default is 0.
\t\t--optimization_method <type=str> 
\t\t\tSpecify how the BL coefficient, pi_1 and alpha are fitted: joint (all at once) or cyclic (one at a time, 
\t\t\trepeated until the log-likelihood stops improving). Default is joint.
\t\t--file_interactive_tree_html <type=int> 
\t\t\tSpecify file_interactive_tree_html. Default is 0.
\t\t--file_newick_tree_png <type=int> 
\t\t\tSpecify file_newick_tree_png. Default is 0.
\t\t--file_phylogenetic_distance_matrix_svg <type=int> 
\t\t\tSpecify file_phylogenetic_distance_matrix_svg. Default is 1.
\t\t--file_sequence_identity_matrix_svg <type=int> 
\t\t\tSpecify file_sequence_identity_matrix_svg. Default is 1.
\t\t--file_binary_mapping_svg <type=int> 
\t\t\tSpecify file_binary_mapping_svg. Default is 1.
\t\t--file_branch_length_models_tsv <type=int>
\t\t\tSpecify file_branch_length_models_tsv. Default is 1.
\t\t--file_table_of_coevolution_tsv <type=int>
\t\t\tSpecify file_table_of_coevolution_tsv. Default is 1.
\t\t--file_simulated_datasets_fastas <type=int>
\t\t\tSpecify file_simulated_datasets_fastas. Default is 1.
\t\t--file_barplot_of_correlation_svg <type=int>
\t\t\tSpecify file_barplot_of_correlation_svg. Default is 1.
\t\t--file_plot_distribution_of_correlation_svg <type=int>
\t\t\tSpecify file_plot_distribution_of_correlation_svg. Default is 1.
\t\t--file_plot_correlation_by_rate_bin_svg <type=int>
\t\t\tSpecify file_plot_correlation_by_rate_bin_svg. Default is 1.
\t\t--file_table_of_posterior_rates_tsv <type=int>
\t\t\tSpecify file_table_of_posterior_rates_tsv. Default is 1.
\t\t--file_table_of_pearson_correlation_tsv <type=int>
\t\t\tSpecify file_table_of_pearson_correlation_tsv. Default is 1.
\t\t--file_table_of_nodes_tsv <type=int>
\t\t\tSpecify file_table_of_nodes_tsv. Default is 1.
\t\t--file_branch_position_probabilities_tsv <type=int>
\t\t\tSpecify file_branch_position_probabilities_tsv. Default is 1.
\t\t--file_table_of_branches_tsv <type=int> 
\t\t\tSpecify file_table_of_branches_tsv. Default is 1.
\t\t--file_log_likelihood_tsv <type=int> 
\t\t\tSpecify file_log_likelihood_tsv. Default is 1.
\t\t--file_table_of_attributes_tsv <type=int> 
\t\t\tSpecify file_table_of_attributes_tsv. Default is 1.
\t\t--file_table_of_parsimony_and_homoplasy_scores_tsv <type=int> 
\t\t\tSpecify file_table_of_parsimony_and_homoplasy_scores_tsv. Default is 1.
\t\t--file_phylogenetic_tree_nwk <type=int> 
\t\t\tSpecify file_phylogenetic_tree_nwk. Default is 1.
\t\t--file_all_nodes_fasta <type=int> 
\t\t\tSpecify file_all_nodes_fasta. Default is 1.
\t\t--rooting_method <type=str> 
\t\t\tSpecify tree rooting method. Possible options: ('mad', 'mvr', 'midpoint', 'outgroup').
\t\t\tmad - Minimal Ancestor Deviation
\t\t\tmvr - Minimum Variance Rooting
\t\t\tmidpoint - Midpoint Rooting
\t\t\toutgroup - Outgroup Rooting
\t\t\tDefault is 'midpoint'.
\t\t--leaf <type=str> 
\t\t\tSpecify leaf for outgroup rooting. Default is ''.
\t\t--e_mail <type=str> 
\t\t\tSpecify e_mail (technical parameter, do not change).'''

MENU = ({'name': 'Home', 'url': 'index',
         'submenu': (), 'title': 'Gain Loss Mapping Engine'
         },
        {'name': 'Overview', 'url': 'overview',
         'submenu': (), 'title': 'Overview'
         },
        {'name': 'Documentation', 'url': 'documentation',
         'submenu': (), 'title': 'Documentation'
         },
        {'name': 'Gallery', 'url': 'gallery',
         'submenu': (), 'title': 'Gallery'
         },
        {'name': 'Source code', 'url': 'source_code',
         'submenu': (), 'title': 'Source code'
         },
        {'name': 'Citing & credits', 'url': 'citing_and_credits',
         'submenu': (), 'title': 'Citing & credits'
         }
        )
