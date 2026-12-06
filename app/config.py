import requests

from time import sleep
from typing import Set, Any

from mail.mail import *

# Terminal Slurm job states other than COMPLETED, with the message shown to the user when the job did not leave its
# own error in result.json (e.g. the scheduler killed it). Without these, a job killed for memory or time was polled
# as if still running until REQUESTS_NUMBER ran out.
JOB_FAILURE_STATES = {
    'OUT_OF_MEMORY': 'The job ran out of memory and was stopped by the server.',
    'TIMEOUT': 'The job exceeded its time limit and was stopped by the server.',
    'CANCELLED': 'The job was cancelled on the server.',
    'NODE_FAIL': 'The job failed because of a server node failure.',
    'BOOT_FAIL': 'The job failed because a server node failed to start.',
    'PREEMPTED': 'The job was preempted on the server.',
    'DEADLINE': 'The job reached its deadline and was stopped by the server.',
    'FAILED': 'The job failed.',
}
JOB_EXPIRED_MESSAGE = 'No answer from the job scheduler in time; the job status is unknown.'


def match_job_state(job_state: str, states: Union[Tuple[str, ...], List[str], Set[str], str]) -> Optional[str]:
    """The first state of `states` contained in `job_state` (Slurm may report e.g. 'CANCELLED by 123'), or None."""
    states = (states, ) if isinstance(states, str) else states
    for state in states:
        if state in job_state:
            return state

    return None


class WebConfig:
    def __init__(self, **attributes):
        self.ACCOUNT = ACCOUNT
        self.PARTITION = PARTITION
        self.MODULE_LOAD = MODULE_LOAD
        self.ENVIRONMENT_DIR = ENVIRONMENT_DIR
        self.ENVIRONMENT_ACTIVATE = ENVIRONMENT_ACTIVATE

        self.BIN_DIR = BIN_DIR
        self.RESULTS_DIR = RESULTS_DIR
        self.LOGS_DIR = LOGS_DIR

        self.IN_DIR = IN_DIR
        self.OUT_DIR = OUT_DIR
        self.RESULTS_URL = RESULTS_URL
        self.LOG_URL = LOG_URL

        self.CURRENT_ARGS = DEFAULT_ARGUMENTS

        self.MSA_FILE_NAME = MSA_FILE_NAME
        self.TREE_FILE_NAME = TREE_FILE_NAME

        self.CALCULATED_ARGS = CALCULATED_ARGS

        self.USE_ATTACHMENTS = False

        self.PROCESS_ID = None
        self.MSA_FILE = None
        self.TREE_FILE = None
        self.JOB_LOGGER = None

        self.HISTORY = list()
        self.CURRENT_JOB = None
        self.OUTPUT_FILE = None
        self.FAIL_MESSAGE = ''
        self.MODE = None
        self.COMMAND_LINE = None

        self.JOBS_NUMBER = JobsCounter()
        if USE_OLD_SUBMITER:
            self.SUBMITER = SlurmSubmiter()
        else:
            self.SUBMITER = SawSubmiter()

        if attributes:
            for key, value in attributes.items():
                if key == 'PROCESS_ID':
                    self.change_process_id(value)
                else:
                    setattr(self, key, value)
        if self.PROCESS_ID is None:
            self.change_process_id()

    def change_process_id(self, process_id: Optional[str] = None):
        self.PROCESS_ID = get_new_process_id() if process_id is None else process_id

        self.OUT_DIR = self.OUT_DIR.joinpath(self.PROCESS_ID)
        self.IN_DIR = self.IN_DIR.joinpath(self.PROCESS_ID)
        check_dir(self.IN_DIR)
        self.OUTPUT_FILE = self.OUT_DIR.joinpath(f'result.json')

        self.MSA_FILE = self.IN_DIR.joinpath(self.MSA_FILE_NAME)
        self.TREE_FILE = self.IN_DIR.joinpath(self.TREE_FILE_NAME)

        self.CALCULATED_ARGS.file_path = self.OUT_DIR

        self.RESULTS_URL = f'{self.RESULTS_URL}/{self.PROCESS_ID}'
        log_file_for_url = str(self.LOGS_DIR.joinpath(self.PROCESS_ID + '.log')).replace('/', '%2F')
        self.LOG_URL = parse.urljoin(self.LOG_URL, f'get_file?file_path={log_file_for_url}&mode=view')
        self.JOB_LOGGER = get_job_logger(f'{self.PROCESS_ID}', self.LOGS_DIR)
        if process_id is None:
            self.JOB_LOGGER.info(f'\n\tcreate a new instance of the WebConfig class'
                                 f'\n\tPROCESS ID: {self.PROCESS_ID}'
                                 f'\n\tSUBMITER: {self.SUBMITER}'
                                 f'\n\tRESULTS_URL: {self.RESULTS_URL}'
                                 f'\n\tLOG_URL: {self.LOG_URL}\n')

    def arguments_filling(self, **arguments):
        dct = zip(('categoriesQuantity', 'alpha', 'pi1', 'coefficientBL', 'probabilityLG', 'numberLG', 'numberDatasets',
                   'eMail', 'isOptimizePi', 'isOptimizePiAverage', 'isOptimizeBL', 'isOptimizeAlpha', 'isDoNotUseCoPAP',
                   'fileInteractiveTreeHtml', 'fileNewickTreePng', 'fileTableOfCoevolutionTsv',
                   'fileSimulatedDatasetsFastas', 'fileBarplotOfCorrelationSvg', 'filePlotDistributionOfCorrelationSvg',
                   'filePlotCorrelationByRateBinSvg', 'fileTableOfPosteriorRatesTsv',
                   'fileTableOfPearsonCorrelationTsv', 'fileTableOfNodesTsv', 'fileBranchPositionProbabilitiesTsv',
                   'fileTableOfBranchesTsv', 'fileLogLikelihoodTsv', 'fileTableOfAttributesTsv',
                   'fileTableOfParsimonyAndHomoplasyScores', 'filePhylogeneticTreeNwk', 'rootingMethod', 'leaf',
                   'isOptimizeBLPerBranch', 'fileBranchLengthModelsTsv', 'branchLengthMinBound', 'branchLengthMaxBound',
                   'fileAllNodesFasta', 'filePhylogeneticDistanceMatrixSvg', 'fileSequenceIdentityMatrixSvg',
                   'fileBinaryMappingSvg', 'optimizationMethod'),
                  ('categories_quantity', 'alpha', 'pi_1', 'coefficient_bl', 'probability_lg', 'number_lg',
                   'number_datasets', 'e_mail', 'is_optimize_pi', 'is_optimize_pi_average', 'is_optimize_bl',
                   'is_optimize_alpha', 'is_do_not_use_copap', 'file_interactive_tree_html',
                   'file_newick_tree_png', 'file_table_of_coevolution_tsv', 'file_simulated_datasets_fastas',
                   'file_barplot_of_correlation_svg', 'file_plot_distribution_of_correlation_svg',
                   'file_plot_correlation_by_rate_bin_svg', 'file_table_of_posterior_rates_tsv',
                   'file_table_of_pearson_correlation_tsv', 'file_table_of_nodes_tsv',
                   'file_branch_position_probabilities_tsv', 'file_table_of_branches_tsv', 'file_log_likelihood_tsv',
                   'file_table_of_attributes_tsv', 'file_table_of_parsimony_and_homoplasy_scores_tsv',
                   'file_phylogenetic_tree_nwk', 'rooting_method', 'leaf', 'is_optimize_bl_per_branch',
                   'file_branch_length_models_tsv', 'branch_length_min_bound', 'branch_length_max_bound',
                   'file_all_nodes_fasta', 'file_phylogenetic_distance_matrix_svg', 'file_sequence_identity_matrix_svg',
                   'file_binary_mapping_svg', 'optimization_method'),
                  ((int, ), (float, ), (float, ), (float, ), (float, ), (int, ), (int, ), (str, ), (int, bool),
                   (int, bool), (int, bool), (int, bool), (int, bool), (int, bool), (int, bool), (int, bool),
                   (int, bool), (int, bool), (int, bool), (int, bool), (int, bool), (int, bool), (int, bool),
                   (int, bool), (int, bool), (int, bool), (int, bool), (int, bool), (int, bool), (str, ),
                   (str, ), (int, bool), (int, bool), (float, ), (float, ), (int, bool), (int, bool), (int, bool),
                   (int, bool), (str, )))
        for in_key, out_key, current_types in dct:
            current_value = arguments.get(in_key)
            if current_value is not None:
                for current_type in current_types:
                    current_value = current_type(current_value)
                self.CURRENT_ARGS.update({out_key: current_value})

        mode = arguments.get('mode')
        self.MODE = ' '.join(mode)
        self.CALCULATED_ARGS.newick_text = arguments.get('newickText')
        self.CALCULATED_ARGS.msa = arguments.get('msaText')
        self.JOB_LOGGER.info(f'\n\tpopulate arguments from web page data'
                             f'\n\tMODE: {self.MODE}'
                             f'\n\tcategories_quantity: {self.CURRENT_ARGS.categories_quantity}'
                             f'\n\talpha: {self.CURRENT_ARGS.alpha}'
                             f'\n\tpi_1: {self.CURRENT_ARGS.pi_1}'
                             f'\n\toptimization_method: {self.CURRENT_ARGS.optimization_method}'
                             f'\n\tcoefficient_bl: {self.CURRENT_ARGS.coefficient_bl}'
                             f'\n\tbranch_length_min_bound: {self.CURRENT_ARGS.branch_length_min_bound}'
                             f'\n\tbranch_length_max_bound: {self.CURRENT_ARGS.branch_length_max_bound}'
                             f'\n\tprobability_lg: {self.CURRENT_ARGS.probability_lg}'
                             f'\n\tnumber_lg: {self.CURRENT_ARGS.number_lg}'
                             f'\n\tnumber_datasets: {self.CURRENT_ARGS.number_datasets}'
                             f'\n\te_mail: {self.CURRENT_ARGS.e_mail}'
                             f'\n\tis_optimize_pi: {self.CURRENT_ARGS.is_optimize_pi}'
                             f'\n\tis_optimize_pi_average: {self.CURRENT_ARGS.is_optimize_pi_average}'
                             f'\n\tis_optimize_alpha: {self.CURRENT_ARGS.is_optimize_alpha}'
                             f'\n\tis_optimize_bl: {self.CURRENT_ARGS.is_optimize_bl}'
                             f'\n\tis_optimize_bl_per_branch: {self.CURRENT_ARGS.is_optimize_bl_per_branch}'
                             f'\n\tis_do_not_use_copap: {self.CURRENT_ARGS.is_do_not_use_copap}'
                             f'\n\tfile_interactive_tree_html: {self.CURRENT_ARGS.file_interactive_tree_html}'
                             f'\n\tfile_newick_tree_png: {self.CURRENT_ARGS.file_newick_tree_png}'
                             f'\n\tfile_phylogenetic_distance_matrix_svg: '
                             f'{self.CURRENT_ARGS.file_phylogenetic_distance_matrix_svg}'
                             f'\n\tfile_sequence_identity_matrix_svg: '
                             f'{self.CURRENT_ARGS.file_sequence_identity_matrix_svg}'
                             f'\n\tfile_binary_mapping_svg: {self.CURRENT_ARGS.file_binary_mapping_svg}'
                             f'\n\tfile_branch_length_models_tsv: {self.CURRENT_ARGS.file_branch_length_models_tsv}'
                             f'\n\tfile_table_of_coevolution_tsv: {self.CURRENT_ARGS.file_table_of_coevolution_tsv}'
                             f'\n\tfile_simulated_datasets_fastas: {self.CURRENT_ARGS.file_simulated_datasets_fastas}'
                             f'\n\tfile_barplot_of_correlation_svg: {self.CURRENT_ARGS.file_barplot_of_correlation_svg}'
                             f'\n\tfile_plot_distribution_of_correlation_svg: '
                             f'{self.CURRENT_ARGS.file_plot_distribution_of_correlation_svg}'
                             f'\n\tfile_plot_correlation_by_rate_bin_svg: '
                             f'{self.CURRENT_ARGS.file_plot_correlation_by_rate_bin_svg}'
                             f'\n\tfile_table_of_posterior_rates_tsv: '
                             f'{self.CURRENT_ARGS.file_table_of_posterior_rates_tsv}'
                             f'\n\tfile_table_of_pearson_correlation_tsv: '
                             f'{self.CURRENT_ARGS.file_table_of_pearson_correlation_tsv}'
                             f'\n\tfile_table_of_nodes_tsv: {self.CURRENT_ARGS.file_table_of_nodes_tsv}'
                             f'\n\tfile_branch_position_probabilities_tsv: '
                             f'{self.CURRENT_ARGS.file_branch_position_probabilities_tsv}'
                             f'\n\tfile_table_of_branches_tsv: {self.CURRENT_ARGS.file_table_of_branches_tsv}'
                             f'\n\tfile_log_likelihood_tsv: {self.CURRENT_ARGS.file_log_likelihood_tsv}'
                             f'\n\tfile_table_of_attributes_tsv: {self.CURRENT_ARGS.file_table_of_attributes_tsv}'
                             f'\n\tfile_table_of_parsimony_and_homoplasy_scores_tsv: '
                             f'{self.CURRENT_ARGS.file_table_of_parsimony_and_homoplasy_scores_tsv}'
                             f'\n\tfile_phylogenetic_tree_nwk: {self.CURRENT_ARGS.file_phylogenetic_tree_nwk}'
                             f'\n\tfile_all_nodes_fasta: {self.CURRENT_ARGS.file_all_nodes_fasta}'
                             f'\n\tnewick_text: {self.CALCULATED_ARGS.newick_text}'
                             f'\n\tmsa: {self.CALCULATED_ARGS.msa}'
                             f'\n\trooting_method: {self.CURRENT_ARGS.rooting_method}'
                             f'\n\tleaf: {self.CURRENT_ARGS.leaf}\n')

    def texts_filling(self) -> None:
        with open(self.TREE_FILE, 'r', encoding='utf-8') as f:
            self.CALCULATED_ARGS.newick_text = f.read().strip()
        with open(self.MSA_FILE, 'r', encoding='utf-8') as f:
            self.CALCULATED_ARGS.msa = f.read().strip()

    def create_tmp_data_files(self) -> None:
        check_dir(self.CALCULATED_ARGS.file_path)

        create_file(self.MSA_FILE, self.CALCULATED_ARGS.msa)
        create_file(self.TREE_FILE, self.CALCULATED_ARGS.newick_text)

        self.JOB_LOGGER.info(f'\n\tcreate input data files'
                             f'\n\tCreated msa file: {self.MSA_FILE}'
                             f'\n\tCreated newick file: {self.TREE_FILE}'
                             f'\n\tOutput files path: {self.CALCULATED_ARGS.file_path}\n')

    def create_command_line(self) -> None:
        if self.CURRENT_ARGS.e_mail:
            e_mail = f'--e_mail {self.CURRENT_ARGS.e_mail} '
        else:
            e_mail = ''
        leaf = f'--leaf {self.CURRENT_ARGS.leaf}' if self.CURRENT_ARGS.leaf else ''
        self.COMMAND_LINE = (
            f'python -m gloome '
            f'--msa_file {self.MSA_FILE} '
            f'--tree_file {self.TREE_FILE} '
            f'--process_id {self.PROCESS_ID} '
            f'--mode {self.MODE} '
            f'--categories_quantity {self.CURRENT_ARGS.categories_quantity} '
            f'--alpha {self.CURRENT_ARGS.alpha} '
            f'--pi_1 {self.CURRENT_ARGS.pi_1} '
            f'--coefficient_bl {self.CURRENT_ARGS.coefficient_bl} '
            f'--branch_length_min_bound {self.CURRENT_ARGS.branch_length_min_bound} '
            f'--branch_length_max_bound {self.CURRENT_ARGS.branch_length_max_bound} '
            f'--probability_lg {self.CURRENT_ARGS.probability_lg} '
            f'--number_lg {self.CURRENT_ARGS.number_lg} '
            f'--number_datasets {self.CURRENT_ARGS.number_datasets} '
            f'{e_mail}'
            f'--is_do_not_use_copap {int(self.CURRENT_ARGS.is_do_not_use_copap)} '
            f'--is_optimize_pi {int(self.CURRENT_ARGS.is_optimize_pi)} '
            f'--is_optimize_pi_average {int(self.CURRENT_ARGS.is_optimize_pi_average)} '
            f'--is_optimize_alpha {int(self.CURRENT_ARGS.is_optimize_alpha)} '
            f'--is_optimize_bl {int(self.CURRENT_ARGS.is_optimize_bl)} '
            f'--is_optimize_bl_per_branch {int(self.CURRENT_ARGS.is_optimize_bl_per_branch)} '
            f'--optimization_method {self.CURRENT_ARGS.optimization_method} '
            f'--file_interactive_tree_html {int(self.CURRENT_ARGS.file_interactive_tree_html)} '
            f'--file_newick_tree_png {int(self.CURRENT_ARGS.file_newick_tree_png)} '
            f'--file_phylogenetic_distance_matrix_svg {int(self.CURRENT_ARGS.file_phylogenetic_distance_matrix_svg)} '
            f'--file_sequence_identity_matrix_svg {int(self.CURRENT_ARGS.file_sequence_identity_matrix_svg)} '
            f'--file_binary_mapping_svg {int(self.CURRENT_ARGS.file_binary_mapping_svg)} '
            f'--file_branch_length_models_tsv {int(self.CURRENT_ARGS.file_branch_length_models_tsv)} '
            f'--file_table_of_coevolution_tsv {int(self.CURRENT_ARGS.file_table_of_coevolution_tsv)} '
            f'--file_simulated_datasets_fastas {int(self.CURRENT_ARGS.file_simulated_datasets_fastas)} '
            f'--file_barplot_of_correlation_svg {int(self.CURRENT_ARGS.file_barplot_of_correlation_svg)} '
            f'--file_plot_distribution_of_correlation_svg '
            f'{int(self.CURRENT_ARGS.file_plot_distribution_of_correlation_svg)} '
            f'--file_plot_correlation_by_rate_bin_svg {int(self.CURRENT_ARGS.file_plot_correlation_by_rate_bin_svg)} '
            f'--file_table_of_posterior_rates_tsv {int(self.CURRENT_ARGS.file_table_of_posterior_rates_tsv)} '
            f'--file_table_of_pearson_correlation_tsv {int(self.CURRENT_ARGS.file_table_of_pearson_correlation_tsv)} '
            f'--file_table_of_nodes_tsv {int(self.CURRENT_ARGS.file_table_of_nodes_tsv)} '
            f'--file_branch_position_probabilities_tsv '
            f'{int(self.CURRENT_ARGS.file_branch_position_probabilities_tsv)} '
            f'--file_table_of_branches_tsv {int(self.CURRENT_ARGS.file_table_of_branches_tsv)} '
            f'--file_log_likelihood_tsv {int(self.CURRENT_ARGS.file_log_likelihood_tsv)} '
            f'--file_table_of_attributes_tsv {int(self.CURRENT_ARGS.file_table_of_attributes_tsv)} '
            f'--file_table_of_parsimony_and_homoplasy_scores_tsv '
            f'{int(self.CURRENT_ARGS.file_table_of_parsimony_and_homoplasy_scores_tsv)} '
            f'--file_phylogenetic_tree_nwk {int(self.CURRENT_ARGS.file_phylogenetic_tree_nwk)} '
            f'--file_all_nodes_fasta {int(self.CURRENT_ARGS.file_all_nodes_fasta)} '
            f'--rooting_method {self.CURRENT_ARGS.rooting_method} '
            f'{leaf}')
        self.JOB_LOGGER.info(f'\n\tcreate a command line: '
                             f'\n\tCOMMAND_LINE: {self.COMMAND_LINE}\n')

    def get_request_body(self, tasks: int = 1, nodes: int = 1, cpus_per_task: int = 2, memory_per_node: int = 16384,
                         time_limit: int = 10080):
        """
         Args:
            tasks (int, optional):                      Number of tasks (default: 1),
            nodes (int, optional):                      Number of nodes (default: 1),
            cpus_per_task (int, optional):              CPUs per task (default: 2),
            memory_per_node (int, optional):            Memory per node in MB (default: 16384),
            time_limit (int, optional):                 Time limit in minutes (default: 10080),
        """
        job_name = f'gloome_{self.PROCESS_ID}'
        prefix = f'{self.PROCESS_ID}_'
        cmd = (f'#!/bin/bash\n'
               f'source ~/.bashrc\n'
               f'cd {self.BIN_DIR}\n'
               f'echo "Loading module..."\n'
               f'{self.MODULE_LOAD}\n'
               f'echo "Activating env..."\n'
               f'{self.ENVIRONMENT_ACTIVATE}\n'
               f'echo "Executing python script..."\n'
               f'{self.COMMAND_LINE}')
        job_slurm = {'script': cmd,
                     'job': {
                         'name': job_name,
                         'partition': self.PARTITION,
                         'account': self.ACCOUNT,
                         'tasks': tasks,
                         'nodes': f'{nodes}',
                         'cpus_per_task': cpus_per_task,
                         'memory_per_node': {'number': memory_per_node, 'set': True},
                         'time_limit': {'number': time_limit, 'set': True},
                         'current_working_directory': f'{self.BIN_DIR}',
                         'standard_output': f'{TMP_DIR.joinpath(f"{prefix}output.txt")}',
                         'standard_error': f'{TMP_DIR.joinpath(f"{prefix}error.txt")}',
                         'environment': [
                             f'PATH={self.ENVIRONMENT_DIR}/bin:/powerapps/share/rocky8/mamba/mamba-1.5.8/condabin:'
                             f'mamba/condabin:/powerapps/share/bin:/usr/local/bin:/usr/bin:/usr/local/sbin:/usr/sbin:'
                             f'/usr/local.cc/bin:/powerapps/share/bin:/usr/local/bin:/usr/bin:/usr/local/sbin:'
                             f'/usr/sbin:/usr/local.cc/bin'
                         ]
                     }}
        job_saw = {
                'script': cmd,
                'partition': self.PARTITION,
                'qos': 'owner',
                'name': job_name,
                'tasks': tasks,
                'nodes': nodes,
                'cpus_per_task': cpus_per_task,
                'memory_per_node': memory_per_node,
                'time_limit': time_limit,
                'current_working_directory': f'{self.BIN_DIR}',
                'standard_output': f'{TMP_DIR.joinpath(f"{prefix}output.txt")}',
                'standard_error': f'{TMP_DIR.joinpath(f"{prefix}error.txt")}',
                'environment': [
                    f'PATH={self.ENVIRONMENT_DIR}/bin:/powerapps/share/rocky8/mamba/mamba-1.5.8/condabin:'
                    f'mamba/condabin:/powerapps/share/bin:/usr/local/bin:/usr/bin:/usr/local/sbin:/usr/sbin:'
                    f'/usr/local.cc/bin:/powerapps/share/bin:/usr/local/bin:/usr/bin:/usr/local/sbin:/usr/sbin:'
                    f'/usr/local.cc/bin'
                ]
        }
        body = {'SlurmSubmiter': job_slurm, 'SawSubmiter': job_saw}
        self.JOB_LOGGER.info(f'\n\tcreate a request body: '
                             f'\n\trequest_body: {body}\n')

        return body.get(self.SUBMITER.get_name())

    def read_response(self) -> Any:
        file_contents = read_file(file_path=self.OUTPUT_FILE)
        json_object = loads_json(file_contents)

        return json_object

    def get_response(self) -> str:
        self.create_command_line()
        request_body = self.get_request_body()

        mail_sender = MailSenderSMTPLib(name=WEBSERVER_NAME_CAPITAL, sender_logger=self.JOB_LOGGER)
        if self.CURRENT_ARGS.e_mail:
            mail_sender.send_info_by_email(receiver=self.CURRENT_ARGS.e_mail, name=self.PROCESS_ID)

        self.CURRENT_JOB = self.SUBMITER.submit_job(json=request_body).get('job_id', self.JOBS_NUMBER.value)
        self.HISTORY.append(self.CURRENT_JOB)
        self.JOB_LOGGER.info(f'\n\tregarding the request being processed'
                             f'\n\tSubmit job (id: {self.CURRENT_JOB})'
                             f'\n\tRequest body: {request_body}\n')

        job_state = self.SUBMITER.check_job_state(self, count=REQUESTS_NUMBER, waiting_time=REQUEST_WAITING_TIME)

        if job_state:
            self.JOB_LOGGER.info(f'\n\tJob state: {job_state}\n')
            job_error = self.read_job_error()
            if job_state in ('COMPLETED', ) and job_error is None:
                recompile_json(self.OUTPUT_FILE, self.PROCESS_ID, True)
                if self.CURRENT_ARGS.e_mail:
                    mail_sender.send_results_by_email(job_state=job_state,
                                                      name=self.PROCESS_ID,
                                                      results_files=self.OUT_DIR,
                                                      receiver=self.CURRENT_ARGS.e_mail,
                                                      use_attachments=self.USE_ATTACHMENTS,
                                                      log_file=Path(self.JOB_LOGGER.handlers[-1].baseFilename),
                                                      included=('.json', '.zip', '.log', '.html', '.png', '.tsv',
                                                                '.nwk', '.fasta', '.fastas', '.svg', ),
                                                      excluded=('result.json', ))

                return 'OK'

            # The job's own error (written to result.json by gloome) is the most precise; otherwise explain the
            # scheduler state.
            if job_error:
                self.FAIL_MESSAGE = job_error
            elif job_state == 'EXPIRED':
                self.FAIL_MESSAGE = JOB_EXPIRED_MESSAGE
            elif job_state == 'COMPLETED':
                self.FAIL_MESSAGE = 'The job ended without producing results.'
            else:
                self.FAIL_MESSAGE = JOB_FAILURE_STATES.get(match_job_state(job_state, tuple(JOB_FAILURE_STATES)),
                                                           JOB_FAILURE_STATES['FAILED'])
            self.JOB_LOGGER.info(f'\n\tJob failed: {self.FAIL_MESSAGE}\n')
            if self.CURRENT_ARGS.e_mail:
                mail_sender.send_results_by_email(job_state=job_state,
                                                  name=self.PROCESS_ID,
                                                  results_files=self.OUT_DIR,
                                                  receiver=self.CURRENT_ARGS.e_mail,
                                                  use_attachments=self.USE_ATTACHMENTS,
                                                  log_file=Path(self.JOB_LOGGER.handlers[-1].baseFilename),
                                                  included=('.log', ))

        return 'FAIL'

    def read_job_error(self) -> Optional[str]:
        """
        None when the job left a normal result.json. Otherwise the reason it did not: the error gloome wrote to
        result.json, '' when the job was killed before writing anything (the caller then falls back to the scheduler
        state), or a message when the file exists but cannot be read.
        """
        if not self.OUTPUT_FILE.is_file():
            return ''
        try:
            result = loads_json(read_file(file_path=self.OUTPUT_FILE))
        except Exception:
            return 'The job ended without writing a readable result.'
        if isinstance(result, dict) and result.get('action_name') == 'error':
            return str(result.get('error_message', '')) or JOB_FAILURE_STATES['FAILED']

        return None


class SawSubmiter:
    def __init__(self):
        self.current_user = USER_NAME
        self.bearer_token = TOKEN
        self.partition = PARTITION

        self.base_url_auth = 'https://saw.tau.ac.il'
        self.api = f"{self.base_url_auth}/slurmapi"

    def __str__(self) -> str:
        return self.get_name()

    def get_name(self) -> str:
        return f'{self.__class__.__name__}'

    def exec_request(self, url: str, method: str = 'GET', **kwargs):
        headers = {
            'Authorization': f'Bearer {self.bearer_token}',
            'X-USERNAME': self.current_user
            }
        response = requests.request(method, url, headers=headers, **kwargs)

        return response

    def get_list_jobs(self, **kwargs):
        """
                Query Parameters
                To avoid performance issues, at least one filter must be provided. The API does not allow unfiltered job
                listings.

            params = {
                'partition':    '(str) '    'Filter by partition name',
                'nodes':        '(str) '    'Filter by node name',
                'gres_used':    '(str) '    'Filter by GRES used',
                'job_user':     '(str) '    'Filter by the SLURM user who submitted the job',
                'job_state':    '(str) '    'Filter by job state (e.g. RUNNING, COMPLETED, FAILED, etc.)'}
        """
        url = f'{self.api}/jobs/'
        return self.exec_request(url, **kwargs)

    def get_job(self, job_id, **kwargs):
        """
            job_id = (int) ID of the job to retrieve from history
        """
        url = f'{self.api}/job/{job_id}/'
        return self.exec_request(url, **kwargs)

    def get_jobs_history(self, **kwargs):
        """
            params = {
                'users':                '(str) '    'CSV list of SLURM usernames',
                'account':              '(str) '    'CSV list of SLURM accounts',
                'state':                '(str) '    'CSV list of job states (e.g. COMPLETED, FAILED)',
                'partition':            '(str) '    'CSV list of partition names',
                'job_name':             '(str) '    'CSV list of job names',
                'start_time':           '(str) '    'Start time (e.g. 2024-01-01 or 2024-01-01T08:00)',
                'end_time':             '(str) '    'End time (e.g. 2024-03-01)',
                'skip_steps':           '(bool) '   'Whether to exclude step-level data (true or false)',
                'show_batch_script':    '(bool) '   'Whether to include the job script in the response',
                'show_job_environment': '(bool) '   'Whether to include the job environment in the response'
            }
        """
        url = f'{self.api}/jobs/history/'
        return self.exec_request(url, **kwargs)

    def get_job_history(self, job_id, **kwargs):
        """
            job_id = (int) ID of the job to retrieve from history
        """
        url = f'{self.api}/jobs/history/{job_id}/'
        return self.exec_request(url, **kwargs)

    def submit_job(self, **kwargs):
        url = f'{self.api}/job/submit/'
        response = self.exec_request(url, method='POST', **kwargs)
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"Error: {response.status_code}, {response.text}")

    def check_job_state(self, conf: WebConfig, state: Union[Tuple[str, ...], List[str], Set[str], str] = 'COMPLETED',
                        count: int = 50, waiting_time: int = 10) -> str:
        while count:
            try:
                job_info = self.get_job(conf.CURRENT_JOB)
            except Exception:
                count -= 1
                sleep(waiting_time)
                continue

            try:
                job_info.raise_for_status()
                job_state = job_info.json().get('job_state', 'RUNNING')
            except requests.exceptions.JSONDecodeError:
                msg1 = f'The server did not return JSON! Status: {job_info.status_code}'
                msg2 = (f'Server response text: '
                        f'{job_info.text[:1000] if job_info.text else "[Response body is completely empty]"}')
                print(msg1)
                print(msg2)
                conf.JOB_LOGGER.info(f'\n\t{msg1}'
                                     f'\n\t{msg2}\n')
                job_state = 'FAILED'
            except requests.exceptions.HTTPError as http_err:
                msg = f'HTTP error: {http_err}'
                print(msg)
                conf.JOB_LOGGER.info(f'\n\t{msg}\n')
                if http_err.response is not None and http_err.response.status_code in (500, 502, 503, 504):
                    conf.JOB_LOGGER.info("\n\t[Temporary server error, retrying...]\n")
                    count -= 1
                    sleep(waiting_time)
                    continue

                job_state = 'FAILED'
            except requests.exceptions.RequestException as req_err:
                msg = f'Network or Request error occurred: {req_err}'
                print(msg)
                conf.JOB_LOGGER.info(f'\n\t{msg}\n')
                job_state = 'FAILED'

            state_filter = list(JOB_FAILURE_STATES)
            state_filter.append(state) if isinstance(state, str) else state_filter.extend(state)
            if match_job_state(job_state, state_filter):
                return job_state
            count -= 1
            sleep(waiting_time)

        return 'EXPIRED'


class SlurmSubmiter:
    def __init__(self):
        self.current_user = USER_NAME
        self.api_key = SECRET_KEY

        self.base_url_auth = 'https://slurmtron.tau.ac.il'
        self.api = f'{self.base_url_auth}/slurmrestd'
        self.generate_token_url = f'{self.base_url_auth}/slurmapi/generate-token/'
        self.version = self.get_version()

    def __str__(self) -> str:
        return self.get_name()

    def get_name(self) -> str:
        return f'{self.__class__.__name__}'

    def generate_token(self):

        """
        Retrieves an API token for SLURM REST API access.

        Parameters:
        url (str): The URL endpoint for obtaining the API token.
        username (str): The username of the user requesting the token.
        api_key (str): The API key provided by the HPC team.

        Returns:
        str: The API token if the request is successful.

        Raises:
        Exception: If the request fails with a non-200 status code.
        """

        payload = {
            'username': self.current_user,
            'api_key': self.api_key
        }
        response = requests.post(self.generate_token_url, data=payload)

        if response.status_code == 200:
            return response.json()  # Assuming the token is returned in JSON format
        else:
            raise Exception(f"Error: {response.status_code}, {response.text}")

    def get_token(self):
        return self.generate_token()['SlurmJWT']

    def exec_request(self, url, method: str = 'GET', **kwargs):
        headers = {
            'X-SLURM-USER-NAME': self.current_user,
            'X-SLURM-USER-TOKEN': self.get_token()
            }
        response = requests.request(method, url, headers=headers, **kwargs)

        return response

    def get_version(self, last_version: bool = True):
        versions_info = self.get_versions_info()
        versions = sorted({re.search(r'(v\d+\.\d+\.\d+)', k).group(1)
                           for k in versions_info.json().get('paths').keys()})

        return versions[-1] if last_version else versions

    def get_versions_info(self):
        url = f'{self.api}/openapi/v3'

        return self.exec_request(url)

    def get_job(self, job_id):
        url = f'{self.api}/slurm/{self.version}/job/{job_id}'

        return self.exec_request(url)

    def get_jobs_state(self):
        url = f'{self.api}/slurm/{self.version}/jobs/state'

        return self.exec_request(url)

    def ping(self):
        url = f'{self.api}/slurm/{self.version}/ping'
        return self.exec_request(url)

    def get_jobs(self):
        url = f'{self.api}/slurm/{self.version}/jobs'

        return self.exec_request(url)

    def submit_job(self, **kwargs):
        url = f'{self.api}/slurm/{self.version}/job/submit'
        response = self.exec_request(url, method='POST', **kwargs)
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"Error: {response.status_code}, {response.text}")

    def check_job_state(self, conf: WebConfig, state: Union[Tuple[str, ...], List[str], Set[str], str] = 'COMPLETED',
                        count: int = 50, waiting_time: int = 10) -> str:
        while count:
            try:
                job_info = self.get_job(conf.CURRENT_JOB)
            except Exception:
                count -= 1
                sleep(waiting_time)
                continue

            try:
                job_info.raise_for_status()
                job_state = ''.join(self.find_in_json(job_info.json(), key='job_state', return_dict=False))
            except requests.exceptions.JSONDecodeError:
                msg1 = f'The server did not return JSON! Status: {job_info.status_code}'
                msg2 = (f'Server response text: '
                        f'{job_info.text[:1000] if job_info.text else "[Response body is completely empty]"}')
                print(msg1)
                print(msg2)
                conf.JOB_LOGGER.info(f'\n\t{msg1}'
                                     f'\n\t{msg2}\n')
                job_state = 'FAILED'
            except requests.exceptions.HTTPError as http_err:
                msg = f'HTTP error: {http_err}'
                print(msg)
                conf.JOB_LOGGER.info(f'\n\t{msg}\n')
                if http_err.response is not None and http_err.response.status_code in (500, 502, 503, 504):
                    conf.JOB_LOGGER.info("\n\t[Temporary server error, retrying...]\n")
                    count -= 1
                    sleep(waiting_time)
                    continue

                job_state = 'FAILED'
            except requests.exceptions.RequestException as req_err:
                msg = f'Network or Request error occurred: {req_err}'
                print(msg)
                conf.JOB_LOGGER.info(f'\n\t{msg}\n')
                job_state = 'FAILED'

            state_filter = list(JOB_FAILURE_STATES)
            state_filter.append(state) if isinstance(state, str) else state_filter.extend(state)
            if match_job_state(job_state, state_filter):
                return job_state
            count -= 1
            sleep(waiting_time)

        return 'EXPIRED'

    @classmethod
    def find_in_json(cls, data: Any, key: Union[bool, int, float, str], value: Optional[Any] = None,
                     return_dict: bool = True) -> Optional[Union[bool, int, float, str]]:
        if isinstance(data, dict):
            if key in data:
                if value is None or data.get(key) == value:
                    return data if return_dict else data.get(key)
            for i in data.values():
                result = cls.find_in_json(i, key, value, return_dict)
                if result is not None:
                    return result
        elif isinstance(data, list):
            for i in data:
                result = cls.find_in_json(i, key, value, return_dict)
                if result is not None:
                    return result
        return None


class JobsCounter:
    def __init__(self, value: int = 0):
        self.value = value

    def inc(self):
        self.value += 1

        return self.value

    def dec(self):
        self.value -= 1

        return self.value
