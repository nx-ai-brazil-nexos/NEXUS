<?php

/*
	Portable fallback for runtimes that do not ship the APCu extension.

	4get uses APCu for request counters, short-lived next-page tokens, scraper
	rotation and captcha state. The official Windows FrankenPHP archive includes
	cURL but not APCu. This file-backed implementation provides the APCu surface
	4get uses and is process-safe through an exclusive flock.
*/

if(!function_exists("apcu_fetch")){

	function _4get_apcu_path(){
		return __DIR__ . "/apcu-polyfill.cache";
	}

	function _4get_apcu_with_lock($callback){
		$handle = fopen(_4get_apcu_path(), "c+");
		if($handle === false || !flock($handle, LOCK_EX)){
			return false;
		}

		$raw = stream_get_contents($handle);
		$data = $raw === false || $raw === "" ? [] : @unserialize($raw);
		if(!is_array($data)){
			$data = [];
		}

		$now = time();
		foreach($data as $key => $entry){
			if(!is_array($entry) || ($entry[0] !== 0 && $entry[0] <= $now)){
				unset($data[$key]);
			}
		}

		$result = $callback($data, $now);
		rewind($handle);
		ftruncate($handle, 0);
		fwrite($handle, serialize($data));
		fflush($handle);
		flock($handle, LOCK_UN);
		fclose($handle);
		return $result;
	}

	function apcu_fetch($key, &$success = null){
		$result = _4get_apcu_with_lock(function(&$data) use ($key){
			if(!array_key_exists($key, $data)){
				return [false, false];
			}
			return [true, $data[$key][1]];
		});
		$success = is_array($result) && $result[0];
		return $success ? $result[1] : false;
	}

	function apcu_exists($key){
		return _4get_apcu_with_lock(function(&$data) use ($key){
			return array_key_exists($key, $data);
		}) === true;
	}

	function apcu_store($key, $value, $ttl = 0){
		return _4get_apcu_with_lock(function(&$data, $now) use ($key, $value, $ttl){
			$data[$key] = [$ttl > 0 ? $now + $ttl : 0, $value];
			return true;
		}) === true;
	}

	function apcu_delete($key){
		return _4get_apcu_with_lock(function(&$data) use ($key){
			if(!array_key_exists($key, $data)){
				return false;
			}
			unset($data[$key]);
			return true;
		}) === true;
	}

	function _4get_apcu_change($key, $step, &$success, $ttl){
		$result = _4get_apcu_with_lock(function(&$data, $now) use ($key, $step, $ttl){
			$value = array_key_exists($key, $data) ? $data[$key][1] : 0;
			if(!is_int($value) && !is_float($value)){
				return [false, false];
			}
			$value += $step;
			$expires = array_key_exists($key, $data) ? $data[$key][0] : ($ttl > 0 ? $now + $ttl : 0);
			$data[$key] = [$expires, $value];
			return [true, $value];
		});
		$success = is_array($result) && $result[0];
		return $success ? $result[1] : false;
	}

	function apcu_inc($key, $step = 1, &$success = null, $ttl = 0){
		return _4get_apcu_change($key, $step, $success, $ttl);
	}

	function apcu_dec($key, $step = 1, &$success = null, $ttl = 0){
		return _4get_apcu_change($key, -$step, $success, $ttl);
	}
}
