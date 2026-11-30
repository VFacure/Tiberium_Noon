using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using Files;

namespace SAGE.CSF;

public class CSF
{
	private const uint iCSF = 1129530912u;

	private const uint iLBL = 1279413280u;

	private const uint iSTR = 1398034976u;

	private byte[] header;

	private byte[] data;

	private Dictionary<string, string> loadedStrings;

	public uint FileType
	{
		get
		{
			return FileHelper.GetUInt(0, header);
		}
		set
		{
			FileHelper.SetUInt(value, 0, header);
		}
	}

	public int Version
	{
		get
		{
			return FileHelper.GetInt(4, header);
		}
		set
		{
			FileHelper.SetInt(value, 4, header);
		}
	}

	public uint LabelsCount
	{
		get
		{
			return FileHelper.GetUInt(8, header);
		}
		set
		{
			FileHelper.SetUInt(value, 8, header);
		}
	}

	public uint LabelsCount2
	{
		get
		{
			return FileHelper.GetUInt(12, header);
		}
		set
		{
			FileHelper.SetUInt(value, 12, header);
		}
	}

	public uint Null
	{
		get
		{
			return FileHelper.GetUInt(16, header);
		}
		set
		{
			FileHelper.SetUInt(value, 16, header);
		}
	}

	public Language Language
	{
		get
		{
			return (Language)FileHelper.GetUInt(20, header);
		}
		set
		{
			FileHelper.SetUInt((uint)value, 20, header);
		}
	}

	public CSF(string path)
	{
		loadedStrings = new Dictionary<string, string>();
		if (!File.Exists(path))
		{
			throw new FileNotFoundException("[String File] The file could not be found!");
		}
		using (FileStream fileStream = File.OpenRead(path))
		{
			using BinaryReader binaryReader = new BinaryReader(fileStream);
			header = binaryReader.ReadBytes(24);
			if (FileType != 1129530912)
			{
				throw new NotSupportedException("[String File] The file is not supported!");
			}
			data = binaryReader.ReadBytes((int)fileStream.Length - 24);
		}
		int num = 0;
		for (int i = 0; i < LabelsCount; i++)
		{
			uint uInt = FileHelper.GetUInt(num, data);
			num += 4;
			if (uInt != 1279413280)
			{
				throw new NotSupportedException("[String File] There was an error parsing the label entry @ position " + num + "!");
			}
			int num2 = FileHelper.GetInt(num, data);
			num += 4;
			if (num2 != 1)
			{
				throw new NotSupportedException("[String File] There was != 1 substrings @ position " + num + "!");
			}
			int num3 = FileHelper.GetInt(num, data);
			num += 4;
			string text = FileHelper.GetString(num, data, num3);
			num += num3;
			uInt = FileHelper.GetUInt(num, data);
			num += 4;
			if (uInt != 1398034976)
			{
				throw new NotSupportedException("[String File] There was an error parsing the string entry @ position " + num + "!");
			}
			int num4 = FileHelper.GetInt(num, data) << 1;
			num += 4;
			byte[] array = new byte[num4];
			for (int j = 0; j < num4; j++)
			{
				array[j] = (byte)(~data[num++]);
			}
			string wideString = FileHelper.GetWideString(0, array);
			if (text.Contains(':'))
			{
				string[] array2 = text.Split(':');
				array2[0] = array2[0].ToUpperInvariant();
				text = array2[0] + ":" + array2[1];
			}
			if (!loadedStrings.ContainsKey(text))
			{
				loadedStrings.Add(text, wideString);
			}
		}
	}

	public string GetLocalizedString(string identifier)
	{
		if (loadedStrings.ContainsKey(identifier))
		{
			return loadedStrings[identifier];
		}
		return $"MISSING: \"{identifier}\"";
	}

	public string GetLocalizedString(string identifier, out bool foundString)
	{
		if (loadedStrings.ContainsKey(identifier))
		{
			foundString = true;
			return loadedStrings[identifier];
		}
		foundString = false;
		return $"MISSING: \"{identifier}\"";
	}
}
