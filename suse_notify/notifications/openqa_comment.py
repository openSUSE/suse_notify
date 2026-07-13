import logging
import requests

from suse_notify.notifications import amqp_subscribe
from suse_notify import ntfy_sh, instance_baseurl

@amqp_subscribe('opensuse.openqa.comment.create')
def openqa_comment(topic, payload):
    if not payload['job_id']:
        return
    job_link = f"{instance_baseurl(topic)}/t{payload['job_id']}"
    job_api = f"{instance_baseurl(topic)}/api/v1/jobs/{payload['job_id']}"
    log = logging.getLogger('suse_notify')
    try:
        job_json = requests.get(job_api).json()
        log.info(f"JSON: {job_json}")
        job_name = job_json["job"]["name"]
        job_link = f"{job_name}: {job_link}"
    except requests.exceptions.RequestException as e:
        log.warning(f"Could not parse {job_json} to extract job details: {e}")
    ntfy_sh("o3-comments", f"{payload['text']}\n\n{job_link}", icon='openqa')
