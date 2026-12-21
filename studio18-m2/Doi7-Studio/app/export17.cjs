'use strict';
const {DEFAULT,validateWorld}=require('./checks/base.cjs');
process.stdout.write(JSON.stringify(validateWorld(DEFAULT)));
