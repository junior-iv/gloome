import re

from typing import Optional, Dict
from smtplib import SMTP, SMTP_SSL
from ssl import create_default_context
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email.mime.text import MIMEText
from email import encoders

from gloome.utils import *


class MailSenderSMTPLib:
    name: str
    sender: str
    receiver: str
    smtp_server: str
    smtp_port: int
    password: str
    report_receivers: List[str]
    log_files_dir: Path
    out_dir: Path
    results: Path
    sender_logger: Optional[logging.Logger]
    mail_logger: logging.Logger

    def __init__(self, **attributes):
        self.sender = ADMIN_EMAIL
        self.smtp_server = SMTP_SERVER
        self.smtp_port = SMTP_PORT
        self.password = ADMIN_PASSWORD
        self.report_receivers = REPORT_RECEIVERS
        self.log_files_dir = LOGS_DIR
        self.out_dir = OUT_DIR
        self.results = RESULTS_URL
        self.receiver = ''
        self.name = ''
        self.sender_logger = None

        self.set_attributes(**attributes)
        self.mail_logger = get_job_logger(f'general_mail_log', LOGS_DIR)

    def set_attributes(self, **attributes) -> None:
        if attributes:
            for key, value in attributes.items():
                if hasattr(self, key):
                    setattr(self, key, value)

    def create_attachments(self, attachment_path: Path, message: MIMEMultipart, use_attachments: bool = False) -> str:
        if use_attachments:
            self.add_attachment_to_email(attachment_path, message)
            return ''
        else:
            # suffixes = ('txt', 'csv', 'tsv', 'nwk', 'tree', 'dot', 'fasta', 'fastas', 'log', 'png', 'svg', 'jpeg',
            #             'jpg', 'html', 'htm', 'json', 'zip', 'rar', '7z', 'gz', 'tgz', 'tar', 'pdf', 'doc', 'dot',
            #             'wiz', 'docx', 'xls', 'xlt', 'xla', 'xlsx', 'ppt', 'pps', 'pps', 'pptx', 'ppsx')
            # mode = 'view' if attachment_path.suffix[1:] in suffixes else 'download'
            mode = 'download'
            file_name = FILE_NAME_DICTIONARY.get(attachment_path.name, '')
            if not file_name:
                if attachment_path.name in (f'{self.name}.log', ):
                    file_name = FILE_NAME_DICTIONARY.get('LogFile.log', '')
                elif attachment_path.name in (f'{self.name}.zip', ):
                    file_name = FILE_NAME_DICTIONARY.get('Archive.zip', '')
            file_name = file_name.replace(f'({attachment_path.suffix[1:]})',  f'({attachment_path.name})')
            return (f'\n<a href="{WEBSERVER_URL}/get_file?file_path={str(attachment_path).replace("/", "%2F")}'
                    f'&mode={mode}" target="_blank">{file_name}</a>')

    def send_email(self, subject: str, attachments: Optional[Union[List[Path], Dict[str, List[Path]]]],
                   body: str, use_attachments: bool = False, receiver: Optional[str] = None, is_error: bool = False
                   ) -> None:
        message = MIMEMultipart()
        message['From'] = self.sender
        message['To'] = self.receiver if receiver is None else receiver
        message['Subject'] = subject

        if isinstance(attachments, (tuple, list)):
            if is_error:
                link_to_results = ''
            else:
                link_to_results = (f'<br><br><b>View the results online:</b><br><br>'
                                   f'{self.create_link_to_results(f"{self.results}/{self.name}")}')
            body += (f'{link_to_results}<br><br><b>Download the result files:</b> click any file name below to open or '
                     f'download it. To get all the files at once, download the Archive ({self.name}.zip) at the end '
                     f'of the list.<br>')
            for attachment_path in attachments:
                body += f'<br>{self.create_attachments(attachment_path, message, use_attachments)}'
            body += f'<br><br><b>The files are kept on the server for 90 days.</b>'
        elif isinstance(attachments, dict):
            for key, value in attachments.items():
                body += f'<br><br><b>{key}:</b>'
                for attachment_path in value:
                    if key == 'Successful runs':
                        attachment_path = self.create_link_to_results(attachment_path)
                    else:
                        attachment_path = self.create_attachments(attachment_path, message, use_attachments)
                    body += f'<br>{attachment_path}'
        if self.sender_logger is not None:
            self.sender_logger.info(f'\n\t{self.name}'
                                    f'\n\t{self.sender}'
                                    f'\n\t{body}\n')
        self.mail_logger.info(f'\n\t{self.name}'
                              f'\n\t{self.sender}'
                              f'\n\t{body}\n')
        message.attach(MIMEText(body, 'html'))

        if self.smtp_port == 587:
            with SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls(context=create_default_context())
                server.login(self.sender, self.password)
                server.send_message(message)
        elif self.smtp_port == 465:
            with SMTP_SSL(self.smtp_server, self.smtp_port) as server:
                server.login(self.sender, self.password)
                server.send_message(message)
        elif self.smtp_port == 0:
            with SMTP(self.smtp_server) as server:
                server.send_message(message)
        elif self.smtp_port == -1:
            with SMTP_SSL(self.smtp_server) as server:
                server.send_message(message)

    def send_info_by_email(self, **kwargs) -> None:
        self.set_attributes(**kwargs)
        subject = f'{WEBSERVER_NAME_CAPITAL.upper()} job #{self.name} has started'
        body = f'<b>{subject} {current_time(short=False)}</b>\n'
        self.send_email(subject, None, body, False)

    def send_results_by_email(self, results_files: Path, log_file: Path,
                              excluded: Optional[Union[Tuple[str, ...], List[str], str]] = None,
                              included: Optional[Union[Tuple[str, ...], List[str], str]] = None,
                              job_state: str = '', use_attachments: bool = False, **kwargs) -> None:
        self.set_attributes(**kwargs)
        subject = f'{WEBSERVER_NAME_CAPITAL.upper()} job #{self.name} is {job_state.lower()}'
        body = f'<b>{subject} {current_time(short=False)}</b>\n'
        attachments = [log_file]
        order_map = {name: index for index, name in enumerate(FILE_NAME_DICTIONARY)}
        sorted_files = sorted(results_files.iterdir(), key=lambda f: (order_map.get(f.name, float('inf')), f.name))
        for entry in sorted_files:
            self.add_attachment_to_list(entry, attachments, excluded, included)
        self.send_email(subject, attachments, body, use_attachments, is_error=job_state in ('FAILED', 'EXPIRED'))

    def send_log_files_list(self, start_date: float, end_date: float,
                            excluded: Optional[Union[Tuple[str, ...], List[str], str]] = None,
                            included: Optional[Union[Tuple[str, ...], List[str], str]] = None,
                            use_attachments: bool = False, **kwargs) -> None:
        self.set_attributes(**kwargs)
        subject = f'{WEBSERVER_NAME_CAPITAL.upper()} Daily Jobs Report'
        body = f'<b>{subject}</b>\n'
        attachments = {'Successful runs': [], 'Failed runs': [], 'Incomplete runs': []}
        for entry in self.log_files_dir.iterdir():
            if start_date <= entry.stat().st_ctime < end_date and bool(re.fullmatch(r'\d{14}\.log', entry.name)):
                process_id = entry.stem
                if self.out_dir.joinpath(process_id).joinpath(f'GLOOME_{process_id}.END_FAIL').exists():
                    self.add_attachment_to_list(entry, attachments.get('Failed runs'), excluded, included)
                elif self.out_dir.joinpath(process_id).joinpath(f'GLOOME_{process_id}.END_OK').exists():
                    attachments.get('Successful runs').append(f'{self.results}/{process_id}')
                else:
                    self.add_attachment_to_list(entry, attachments.get('Incomplete runs'), excluded, included)
        for receiver in self.report_receivers:
            self.send_email(subject, attachments, body, use_attachments, receiver)

    def create_link_to_results(self, result_path: Union[Path, str]) -> str:
        if isinstance(result_path, str):
            result_path = Path(result_path)
        return (f'\n<a href="{result_path}" target="_blank">{WEBSERVER_NAME_CAPITAL.upper()} job '
                f'#{result_path.name} result</a>')

    @staticmethod
    def add_attachment_to_list(entry: Path, attachments: List[Path],
                               excluded: Optional[Union[Tuple[str, ...], List[str], str]] = None,
                               included: Optional[Union[Tuple[str, ...], List[str], str]] = None) -> None:
        includ = (included is None or entry.name in included or entry.suffix in included
                  or entry.suffix[1:] in included)
        exclud = (excluded is not None and (entry.name in excluded or entry.suffix in excluded
                                            or entry.suffix[1:] in excluded))
        if entry.is_file() and not exclud and includ:
            attachments.append(entry)

    @staticmethod
    def add_attachment_to_email(attachment_path: Path, message: MIMEMultipart) -> None:
        with open(attachment_path, 'rb') as attachment:
            part = MIMEBase('application', 'octet-stream')
            part.set_payload(attachment.read().strip())

        encoders.encode_base64(part)
        part.add_header('Content-Disposition',
                        f'attachment; filename= {attachment_path.name}',
                        )
        message.attach(part)
