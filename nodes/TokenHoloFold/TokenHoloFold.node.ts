import { NodeConnectionTypes, type INodeType, type INodeTypeDescription } from 'n8n-workflow';

export class TokenHoloFold implements INodeType {
	description: INodeTypeDescription = {
		displayName: 'TokenHoloFold',
		name: 'tokenHoloFold',
		icon: { light: 'file:../../icons/bbf.svg', dark: 'file:../../icons/bbf.svg' },
		group: ['input'],
		version: 1,
		usableAsTool: true,
		subtitle: '={{$parameter["operation"]}}',
		description: 'Verify registered releases and inspect trial usage with TokenHoloFold',
		defaults: { name: 'TokenHoloFold' },
		inputs: [NodeConnectionTypes.Main],
		outputs: [NodeConnectionTypes.Main],
		credentials: [{ name: 'tokenHoloFoldApi', required: true }],
		requestDefaults: {
			baseURL: '={{$credentials.serviceOrigin}}',
			headers: { Accept: 'application/json' },
			disableFollowRedirect: true,
		},
		properties: [
			{
				displayName: 'Operation',
				name: 'operation',
				type: 'options',
				noDataExpression: true,
				options: [
					{
						name: 'Check Release',
						value: 'check',
						action: 'Check a release',
						description: 'Check a registered source against its pinned manifest',
						routing: { request: { method: 'POST', url: '/v1/checks' } },
					},
					{
						name: 'Get Trial Statement',
						value: 'statement',
						action: 'Get a trial statement',
						description: 'Read the number of completed checks and the trial fee',
						routing: { request: { method: 'GET', url: '/v1/statement' } },
					},
				],
				default: 'check',
			},
			{
				displayName: 'Source Name',
				name: 'source',
				type: 'string',
				default: '',
				placeholder: 'original',
				required: true,
				description: 'Name registered to this trial. For the sample releases, use original, revised, or withdrawn.',
				displayOptions: { show: { operation: ['check'] } },
				routing: { send: { type: 'body', property: 'source' } },
			},
			{
				displayName: 'Job ID',
				name: 'jobId',
				type: 'string',
				default: '',
				placeholder: 'release-001',
				required: true,
				description: 'Use the same ID when retrying the same check. Use a new ID for each new check.',
				displayOptions: { show: { operation: ['check'] } },
				routing: { send: { type: 'body', property: 'job_id' } },
			},
		],
	};
}
