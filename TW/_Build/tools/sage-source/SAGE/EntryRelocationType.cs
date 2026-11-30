using System;
using System.Xml;
using Files;
using SAGE.Types;
using SAGE.WrathEdXML.AssetDefinition;

namespace SAGE;

public class EntryRelocationType : BaseEntryType
{
	public string AssetType { get; protected set; }

	public string Description { get; protected set; }

	public EntryRelocationType(SAGE.WrathEdXML.AssetDefinition.EntryRelocationType entry)
		: base(entry)
	{
		AssetType = entry.AssetType;
		Description = entry.Description;
	}

	public override bool Compile(Uri baseUri, BinaryAsset asset, XmlNode node, GameDefinition game, string trace, ref int position, out string ErrorDescription)
	{
		bool flag = false;
		if (base.IsAttribute)
		{
			foreach (XmlAttribute attribute in node.Attributes)
			{
				if (!(attribute.Name == base.id))
				{
					continue;
				}
				flag = true;
				switch (AssetType)
				{
				case "String":
				{
					string value = attribute.Value;
					if (value != string.Empty)
					{
						BinaryAsset binaryAsset6 = new BinaryAsset(8);
						if (asset.SubAssets.ContainsKey(position)) throw new InvalidOperationException("Duplicate relocation at "+trace+" field "+base.id+" XML "+node.Name+" offset "+position); asset.SubAssets.Add(position, binaryAsset6);
						int length = value.Length;
						FileHelper.SetInt(length, 0, binaryAsset6.Content);
						length += 4 - (length & 3);
						BinaryAsset binaryAsset7 = new BinaryAsset(length);
						FileHelper.SetString(value, 0, binaryAsset7.Content);
						binaryAsset6.SubAssets.Add(4, binaryAsset7);
					}
					break;
				}
				case "Byte":
				{
					string value = attribute.Value;
					if (value != string.Empty)
					{
						BinaryAsset binaryAsset11 = new BinaryAsset(4);
						if (asset.SubAssets.ContainsKey(position)) throw new InvalidOperationException("Duplicate relocation at "+trace+" field "+base.id+" XML "+node.Name+" offset "+position); asset.SubAssets.Add(position, binaryAsset11);
						FileHelper.SetByte(byte.Parse(value), 0, binaryAsset11.Content);
					}
					break;
				}
				case "Angle":
				{
					string value = attribute.Value;
					if (value != string.Empty)
					{
						BinaryAsset binaryAsset2 = new BinaryAsset(4);
						if (asset.SubAssets.ContainsKey(position)) throw new InvalidOperationException("Duplicate relocation at "+trace+" field "+base.id+" XML "+node.Name+" offset "+position); asset.SubAssets.Add(position, binaryAsset2);
						Angle angle = new Angle(value);
						FileHelper.SetFloat(angle.Value, 0, binaryAsset2.Content);
					}
					break;
				}
				case "Percentage":
				{
					string value = attribute.Value;
					if (value != string.Empty)
					{
						BinaryAsset binaryAsset9 = new BinaryAsset(4);
						if (asset.SubAssets.ContainsKey(position)) throw new InvalidOperationException("Duplicate relocation at "+trace+" field "+base.id+" XML "+node.Name+" offset "+position); asset.SubAssets.Add(position, binaryAsset9);
						Percentage percentage = new Percentage(value);
						FileHelper.SetFloat(percentage.Value, 0, binaryAsset9.Content);
					}
					break;
				}
				case "SageBool":
				{
					string value = attribute.Value;
					if (value != string.Empty)
					{
						BinaryAsset binaryAsset4 = new BinaryAsset(4);
						if (asset.SubAssets.ContainsKey(position)) throw new InvalidOperationException("Duplicate relocation at "+trace+" field "+base.id+" XML "+node.Name+" offset "+position); asset.SubAssets.Add(position, binaryAsset4);
						SageBool sageBool = new SageBool(value);
						FileHelper.SetBool(sageBool.Value, 0, binaryAsset4.Content);
					}
					break;
				}
				case "SageInt":
				{
					string value = attribute.Value;
					if (value != string.Empty)
					{
						BinaryAsset binaryAsset12 = new BinaryAsset(4);
						if (asset.SubAssets.ContainsKey(position)) throw new InvalidOperationException("Duplicate relocation at "+trace+" field "+base.id+" XML "+node.Name+" offset "+position); asset.SubAssets.Add(position, binaryAsset12);
						SageInt sageInt = new SageInt(value);
						FileHelper.SetInt(sageInt.Value, 0, binaryAsset12.Content);
					}
					break;
				}
				case "SageReal":
				{
					string value = attribute.Value;
					if (value != string.Empty)
					{
						BinaryAsset binaryAsset10 = new BinaryAsset(4);
						if (asset.SubAssets.ContainsKey(position)) throw new InvalidOperationException("Duplicate relocation at "+trace+" field "+base.id+" XML "+node.Name+" offset "+position); asset.SubAssets.Add(position, binaryAsset10);
						SageReal sageReal = new SageReal(value);
						FileHelper.SetFloat(sageReal.Value, 0, binaryAsset10.Content);
					}
					break;
				}
				case "SageUnsignedInt":
				{
					string value = attribute.Value;
					if (value != string.Empty)
					{
						BinaryAsset binaryAsset8 = new BinaryAsset(4);
						if (asset.SubAssets.ContainsKey(position)) throw new InvalidOperationException("Duplicate relocation at "+trace+" field "+base.id+" XML "+node.Name+" offset "+position); asset.SubAssets.Add(position, binaryAsset8);
						SageUnsignedInt sageUnsignedInt = new SageUnsignedInt(value);
						FileHelper.SetUInt(sageUnsignedInt.Value, 0, binaryAsset8.Content);
					}
					break;
				}
				case "SageUnsignedShort":
				{
					string value = attribute.Value;
					if (value != string.Empty)
					{
						BinaryAsset binaryAsset5 = new BinaryAsset(4);
						if (asset.SubAssets.ContainsKey(position)) throw new InvalidOperationException("Duplicate relocation at "+trace+" field "+base.id+" XML "+node.Name+" offset "+position); asset.SubAssets.Add(position, binaryAsset5);
						SageUnsignedShort sageUnsignedShort = new SageUnsignedShort(value);
						FileHelper.SetUShort(sageUnsignedShort.Value, 0, binaryAsset5.Content);
					}
					break;
				}
				case "Time":
				{
					string value = attribute.Value;
					if (value != string.Empty)
					{
						BinaryAsset binaryAsset3 = new BinaryAsset(4);
						if (asset.SubAssets.ContainsKey(position)) throw new InvalidOperationException("Duplicate relocation at "+trace+" field "+base.id+" XML "+node.Name+" offset "+position); asset.SubAssets.Add(position, binaryAsset3);
						Time time = new Time(value);
						FileHelper.SetFloat(time.Value, 0, binaryAsset3.Content);
					}
					break;
				}
				case "Velocity":
				{
					string value = attribute.Value;
					if (value != string.Empty)
					{
						BinaryAsset binaryAsset = new BinaryAsset(4);
						if (asset.SubAssets.ContainsKey(position)) throw new InvalidOperationException("Duplicate relocation at "+trace+" field "+base.id+" XML "+node.Name+" offset "+position); asset.SubAssets.Add(position, binaryAsset);
						Velocity velocity = new Velocity(value);
						FileHelper.SetFloat(velocity.Value, 0, binaryAsset.Content);
					}
					break;
				}
				}
				foreach (BaseAssetType assetType3 in game.Assets.AssetTypes)
				{
					if (!(assetType3.id == AssetType))
					{
						continue;
					}
					int length2 = assetType3.GetLength(game);
					BinaryAsset binaryAsset13 = new BinaryAsset(length2);
					if (asset.SubAssets.ContainsKey(position)) throw new InvalidOperationException("Duplicate relocation at "+trace+" field "+base.id+" XML "+node.Name+" offset "+position); asset.SubAssets.Add(position, binaryAsset13);
					trace = trace + "." + base.id;
					Type type = assetType3.GetType();
					int position2 = 0;
					if (type == typeof(EnumAssetType))
					{
						EnumAssetType enumAssetType = assetType3 as EnumAssetType;
						FileHelper.SetUInt(enumAssetType.GetValue(attribute.Value.Trim()), position2, binaryAsset13.Content);
						position2 += 4;
						continue;
					}
					if (type == typeof(FlagsAssetType))
					{
						FlagsAssetType flagsAssetType = assetType3 as FlagsAssetType;
						int num = flagsAssetType.NumSpans(game);
						string value = attribute.Value.Trim();
						if (value.Length > 0)
						{
							string[] array = value.Split(new char[4] { ' ', '\n', '\r', '\t' }, StringSplitOptions.RemoveEmptyEntries);
							string[] array2 = array;
							foreach (string value2 in array2)
							{
								uint[] value3 = flagsAssetType.GetValue(value2, game);
								if (value3 != null)
								{
									FileHelper.SetUInt(FileHelper.GetUInt((int)(position2 + (value3[0] << 2)), binaryAsset13.Content) | value3[1], (int)(position2 + (value3[0] << 2)), binaryAsset13.Content);
								}
							}
						}
						position2 += num << 2;
						break;
					}
					AssetType assetType = assetType3 as AssetType;
					BaseEntryType[] entries = assetType.Entries;
					foreach (BaseEntryType baseEntryType in entries)
					{
						if (!baseEntryType.Compile(baseUri, binaryAsset13, attribute, game, trace, ref position2, out ErrorDescription))
						{
							return false;
						}
					}
				}
			}
		}
		else
		{
			foreach (XmlNode childNode in node.ChildNodes)
			{
				if (!(childNode.Name == base.id))
				{
					continue;
				}
				flag = true;
				switch (AssetType)
				{
				case "String":
				{
					string innerText = childNode.InnerText;
					if (innerText != string.Empty)
					{
						BinaryAsset binaryAsset19 = new BinaryAsset(8);
						if (asset.SubAssets.ContainsKey(position)) throw new InvalidOperationException("Duplicate relocation at "+trace+" field "+base.id+" XML "+node.Name+" offset "+position); asset.SubAssets.Add(position, binaryAsset19);
						int length3 = innerText.Length;
						FileHelper.SetInt(length3, 0, binaryAsset19.Content);
						length3 += 4 - (length3 & 3);
						BinaryAsset binaryAsset20 = new BinaryAsset(length3);
						FileHelper.SetString(innerText, 0, binaryAsset20.Content);
						binaryAsset19.SubAssets.Add(4, binaryAsset20);
					}
					break;
				}
				case "Byte":
				{
					string innerText = childNode.InnerText;
					if (innerText != string.Empty)
					{
						BinaryAsset binaryAsset24 = new BinaryAsset(4);
						if (asset.SubAssets.ContainsKey(position)) throw new InvalidOperationException("Duplicate relocation at "+trace+" field "+base.id+" XML "+node.Name+" offset "+position); asset.SubAssets.Add(position, binaryAsset24);
						FileHelper.SetByte(byte.Parse(innerText), 0, binaryAsset24.Content);
					}
					break;
				}
				case "Angle":
				{
					string innerText = childNode.InnerText;
					if (innerText != string.Empty)
					{
						BinaryAsset binaryAsset15 = new BinaryAsset(4);
						if (asset.SubAssets.ContainsKey(position)) throw new InvalidOperationException("Duplicate relocation at "+trace+" field "+base.id+" XML "+node.Name+" offset "+position); asset.SubAssets.Add(position, binaryAsset15);
						Angle angle2 = new Angle(innerText);
						FileHelper.SetFloat(angle2.Value, 0, binaryAsset15.Content);
					}
					break;
				}
				case "Percentage":
				{
					string innerText = childNode.InnerText;
					if (innerText != string.Empty)
					{
						BinaryAsset binaryAsset22 = new BinaryAsset(4);
						if (asset.SubAssets.ContainsKey(position)) throw new InvalidOperationException("Duplicate relocation at "+trace+" field "+base.id+" XML "+node.Name+" offset "+position); asset.SubAssets.Add(position, binaryAsset22);
						Percentage percentage2 = new Percentage(innerText);
						FileHelper.SetFloat(percentage2.Value, 0, binaryAsset22.Content);
					}
					break;
				}
				case "SageBool":
				{
					string innerText = childNode.InnerText;
					if (innerText != string.Empty)
					{
						BinaryAsset binaryAsset17 = new BinaryAsset(4);
						if (asset.SubAssets.ContainsKey(position)) throw new InvalidOperationException("Duplicate relocation at "+trace+" field "+base.id+" XML "+node.Name+" offset "+position); asset.SubAssets.Add(position, binaryAsset17);
						SageBool sageBool2 = new SageBool(innerText);
						FileHelper.SetBool(sageBool2.Value, 0, binaryAsset17.Content);
					}
					break;
				}
				case "SageInt":
				{
					string innerText = childNode.InnerText;
					if (innerText != string.Empty)
					{
						BinaryAsset binaryAsset25 = new BinaryAsset(4);
						if (asset.SubAssets.ContainsKey(position)) throw new InvalidOperationException("Duplicate relocation at "+trace+" field "+base.id+" XML "+node.Name+" offset "+position); asset.SubAssets.Add(position, binaryAsset25);
						SageInt sageInt2 = new SageInt(innerText);
						FileHelper.SetInt(sageInt2.Value, 0, binaryAsset25.Content);
					}
					break;
				}
				case "SageReal":
				{
					string innerText = childNode.InnerText;
					if (innerText != string.Empty)
					{
						BinaryAsset binaryAsset23 = new BinaryAsset(4);
						if (asset.SubAssets.ContainsKey(position)) throw new InvalidOperationException("Duplicate relocation at "+trace+" field "+base.id+" XML "+node.Name+" offset "+position); asset.SubAssets.Add(position, binaryAsset23);
						SageReal sageReal2 = new SageReal(innerText);
						FileHelper.SetFloat(sageReal2.Value, 0, binaryAsset23.Content);
					}
					break;
				}
				case "SageUnsignedInt":
				{
					string innerText = childNode.InnerText;
					if (innerText != string.Empty)
					{
						BinaryAsset binaryAsset21 = new BinaryAsset(4);
						if (asset.SubAssets.ContainsKey(position)) throw new InvalidOperationException("Duplicate relocation at "+trace+" field "+base.id+" XML "+node.Name+" offset "+position); asset.SubAssets.Add(position, binaryAsset21);
						SageUnsignedInt sageUnsignedInt2 = new SageUnsignedInt(innerText);
						FileHelper.SetUInt(sageUnsignedInt2.Value, 0, binaryAsset21.Content);
					}
					break;
				}
				case "SageUnsignedShort":
				{
					string innerText = childNode.InnerText;
					if (innerText != string.Empty)
					{
						BinaryAsset binaryAsset18 = new BinaryAsset(4);
						if (asset.SubAssets.ContainsKey(position)) throw new InvalidOperationException("Duplicate relocation at "+trace+" field "+base.id+" XML "+node.Name+" offset "+position); asset.SubAssets.Add(position, binaryAsset18);
						SageUnsignedShort sageUnsignedShort2 = new SageUnsignedShort(innerText);
						FileHelper.SetUShort(sageUnsignedShort2.Value, 0, binaryAsset18.Content);
					}
					break;
				}
				case "Time":
				{
					string innerText = childNode.InnerText;
					if (innerText != string.Empty)
					{
						BinaryAsset binaryAsset16 = new BinaryAsset(4);
						if (asset.SubAssets.ContainsKey(position)) throw new InvalidOperationException("Duplicate relocation at "+trace+" field "+base.id+" XML "+node.Name+" offset "+position); asset.SubAssets.Add(position, binaryAsset16);
						Time time2 = new Time(innerText);
						FileHelper.SetFloat(time2.Value, 0, binaryAsset16.Content);
					}
					break;
				}
				case "Velocity":
				{
					string innerText = childNode.InnerText;
					if (innerText != string.Empty)
					{
						BinaryAsset binaryAsset14 = new BinaryAsset(4);
						if (asset.SubAssets.ContainsKey(position)) throw new InvalidOperationException("Duplicate relocation at "+trace+" field "+base.id+" XML "+node.Name+" offset "+position); asset.SubAssets.Add(position, binaryAsset14);
						Velocity velocity2 = new Velocity(innerText);
						FileHelper.SetFloat(velocity2.Value, 0, binaryAsset14.Content);
					}
					break;
				}
				}
				foreach (BaseAssetType assetType4 in game.Assets.AssetTypes)
				{
					if (!(assetType4.id == AssetType))
					{
						continue;
					}
					int length4 = assetType4.GetLength(game);
					BinaryAsset binaryAsset26 = new BinaryAsset(length4);
					if (asset.SubAssets.ContainsKey(position)) throw new InvalidOperationException("Duplicate relocation at "+trace+" field "+base.id+" XML "+node.Name+" offset "+position); asset.SubAssets.Add(position, binaryAsset26);
					trace = trace + "." + base.id;
					Type type2 = assetType4.GetType();
					int position3 = 0;
					if (type2 == typeof(EnumAssetType))
					{
						EnumAssetType enumAssetType2 = assetType4 as EnumAssetType;
						FileHelper.SetUInt(enumAssetType2.GetValue(childNode.InnerText.Trim()), position3, binaryAsset26.Content);
						position3 += 4;
						continue;
					}
					if (type2 == typeof(FlagsAssetType))
					{
						FlagsAssetType flagsAssetType2 = assetType4 as FlagsAssetType;
						int num2 = flagsAssetType2.NumSpans(game);
						string innerText = childNode.InnerText.Trim();
						if (innerText.Length > 0)
						{
							string[] array3 = innerText.Split(new char[4] { ' ', '\n', '\r', '\t' }, StringSplitOptions.RemoveEmptyEntries);
							string[] array4 = array3;
							foreach (string value4 in array4)
							{
								uint[] value5 = flagsAssetType2.GetValue(value4, game);
								if (value5 != null)
								{
									FileHelper.SetUInt(FileHelper.GetUInt((int)(position3 + (value5[0] << 2)), binaryAsset26.Content) | value5[1], (int)(position3 + (value5[0] << 2)), binaryAsset26.Content);
								}
							}
						}
						position3 += num2 << 2;
						break;
					}
					AssetType assetType2 = assetType4 as AssetType;
					BaseEntryType[] entries2 = assetType2.Entries;
					foreach (BaseEntryType baseEntryType2 in entries2)
					{
						if (!baseEntryType2.Compile(baseUri, binaryAsset26, childNode, game, trace, ref position3, out ErrorDescription))
						{
							return false;
						}
					}
				}
			}
		}
		if (!flag && base.IsRequired)
		{
			if (base.IsAttribute)
			{
				ErrorDescription = $"Critical Error: The required attribute {base.id} was not found in:\n{trace}";
			}
			else
			{
				ErrorDescription = $"Critical Error: The required element {base.id} was not found in:\n{trace}";
			}
			return false;
		}
		if (!flag)
		{
		}
		position += 4;
		ErrorDescription = string.Empty;
		return true;
	}
}
