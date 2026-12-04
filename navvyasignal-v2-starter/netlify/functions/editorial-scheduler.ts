import type {Config,Context} from '@netlify/functions';
import {getStore} from '@netlify/blobs';
import {schedulerConfiguration} from '../../src/lib/scheduler-rollout.ts';
import {schedulerActive,dueJobs,dispatchOnce,v3FallbackJob} from '../../src/lib/editorial-scheduler.ts';

export default async (_req:Request, context:Context) => {
  // Publish the scheduler credential and probe configuration with this deployment.
  const now = new Date();
  const {mode,startAt} = schedulerConfiguration(Netlify.env.get('V2_SCHEDULER_MODE'),Netlify.env.get('V2_SCHEDULER_START_AT'));
  if (context.deploy.context !== 'production') return;
  if (mode !== 'probe' && !schedulerActive(mode,startAt,now)) return;
  const token = Netlify.env.get('V2_GITHUB_ACTIONS_TOKEN')?.trim();
  if (!token) throw new Error('V2_GITHUB_ACTIONS_TOKEN is missing');
  const store = getStore({name:'v2-scheduler-dispatches',consistency:'strong'});
  const jobs = mode === 'probe' ? [{
    key:'connectivity-probe-restored-2026-10-02',runType:'probe',editionDate:now.toISOString().slice(0,10),
    workflow:'v2-scheduler-probe.yml',dueAt:now.toISOString()
  }] : dueJobs(now,startAt!);
  if (mode === 'live' && now.getUTCMinutes() >= 20 && now.getUTCMinutes() <= 30) {
    try {
      const fallback = await v3FallbackJob(now, token, store);
      if (fallback) jobs.push(fallback);
    } catch (error) {
      console.error('V3 scheduler fallback check failed', error);
    }
  }
  for (const job of jobs) {
    try {
      const result = await dispatchOnce(job,token,store);
      console.log(JSON.stringify({scheduler:result,key:job.key,dueAt:job.dueAt}));
    } catch (error) {
      console.error('Scheduler dispatch failed',job.key,error);
    }
  }
};
export const config:Config = {schedule:'*/5 * * * *'};
