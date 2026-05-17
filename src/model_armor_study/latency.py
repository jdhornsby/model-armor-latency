"""Latency study: per-call timing across all templates and prompt lengths."""

import logging

from model_armor_study.client import ModelArmorClient
from model_armor_study.config import ALL_TEMPLATES, StudyConfig
from model_armor_study.fixtures import generate_length_prompt
from model_armor_study.results import LatencyRecord, ResultWriter
from model_armor_study.timing import time_call

logger = logging.getLogger(__name__)


def run_latency(
    config: StudyConfig, client: ModelArmorClient, writer: ResultWriter
) -> list[LatencyRecord]:
    records: list[LatencyRecord] = []
    prompts = {bucket: generate_length_prompt(bucket) for bucket in config.length_buckets}

    total_cells = len(ALL_TEMPLATES) * len(config.length_buckets)
    cell_idx = 0

    for template_name, template_id in ALL_TEMPLATES.items():
        for bucket in config.length_buckets:
            cell_idx += 1
            prompt = prompts[bucket]
            truncated = config.has_pi_filter(template_id) and bucket > 512

            logger.info(
                "[%d/%d] template=%s bucket=%d tokens (truncated=%s), n=%d",
                cell_idx,
                total_cells,
                template_name,
                bucket,
                truncated,
                config.n_calls,
            )

            for i in range(config.n_calls):
                timed = time_call(lambda t=template_id, pr=prompt: client.sanitize_prompt(t, pr))
                records.append(
                    LatencyRecord(
                        template_id=template_id,
                        length_bucket=bucket,
                        call_index=i,
                        duration_ms=timed.duration_ms,
                        truncated=timed.value.truncated,
                    )
                )

    logger.info("Latency sweep complete: %d total calls recorded", len(records))
    writer.write_latency(records)
    return records
